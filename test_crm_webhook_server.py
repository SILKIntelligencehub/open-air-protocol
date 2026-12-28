import http.client
import json
import tempfile
import threading
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

from crm_webhook_server import GateServer, GovernanceStore, RateLimiter


WORKFLOW_KEY = "w" * 40
APPROVER_KEY = "a" * 40
SIGNING_KEY = "s" * 40
EVENT = {
    "event_id": "event-001",
    "ticket_id": "ticket-001",
    "agent_id": "demo-agent",
    "proposed_action": "cancel_and_refund",
    "door_type": "one_way_door",
    "model_confidence": 0.9,
    "currency": "ZAR",
    "financial_exposure_amount": 4200,
}


class GateTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.output = Path(self.directory.name) / "traces.jsonld"
        self.server = GateServer(
            ("127.0.0.1", 0),
            GovernanceStore(self.output, signing_key=SIGNING_KEY, signing_key_id="test-key"),
            WORKFLOW_KEY,
            APPROVER_KEY,
        )
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.directory.cleanup()

    def post(self, path, payload, key=WORKFLOW_KEY):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            connection.request(
                "POST", path, json.dumps(payload),
                {"Content-Type": "application/json", "X-AIR-API-Key": key},
            )
            response = connection.getresponse()
            return response.status, json.loads(response.read())
        finally:
            connection.close()

    def test_hold_review_approval_and_persistence(self):
        status, result = self.post("/evaluate", EVENT)
        self.assertEqual(status, 200)
        self.assertEqual(result["decision"], "HOLD_FOR_HUMAN_APPROVAL")
        trace_id = result["trace_id"]
        record = json.loads(self.output.read_text(encoding="utf-8"))[0]
        self.assertEqual(record["value_realisation_ledger"]["final_status"], "pending_human_review")
        self.assertEqual(len(record["execution_chain"]), 1)
        self.assertEqual(record["regulatory_compliance"]["assessment"], "not_assessed")
        self.assertEqual(record["value_realisation_ledger"]["currency"], "ZAR")
        self.assertEqual(record["value_realisation_ledger"]["financial_exposure_amount"], 4200)
        self.assertEqual(self.post("/approve", {"trace_id": trace_id, "approver_id": "supervisor",
                                               "decision": "approve"})[0], 401)
        approval = {
            "trace_id": trace_id,
            "approver_id": "supervisor",
            "decision": "approve",
            "rationale_tag": "policy_checked",
            "workaround_friction_log": "Synthetic review friction note",
        }
        self.assertEqual(self.post("/approve", approval, APPROVER_KEY)[0], 409)
        self.assertEqual(self.post("/review/start", {"trace_id": trace_id, "approver_id": "supervisor"},
                                   APPROVER_KEY)[0], 200)
        status, result = self.post("/approve", approval, APPROVER_KEY)
        self.assertEqual((status, result["decision"]), (200, "APPROVED"))
        record = GovernanceStore(self.output).find_trace(trace_id)
        self.assertEqual(record["value_realisation_ledger"]["final_status"],
                         "approved_pending_external_execution")
        self.assertGreaterEqual(
            record["execution_chain"][1]["neuroscience_telemetry"]["review_duration_seconds"],
            0,
        )
        self.assertNotIn(
            "review_elapsed_seconds",
            record["execution_chain"][1]["neuroscience_telemetry"],
        )
        self.assertEqual(
            record["execution_chain"][1]["behavioral_telemetry"]["rationale_tag"],
            "policy_checked",
        )
        self.assertEqual(
            record["execution_chain"][1]["behavioral_telemetry"]["workaround_friction_log"],
            "Synthetic review friction note",
        )
        self.assertEqual(self.post("/status", {"trace_id": trace_id})[1]["decision"], "APPROVED")
        self.assertEqual(self.post("/approve", approval, APPROVER_KEY)[0], 200)
        self.assertEqual(self.post("/approve", dict(approval, decision="reject"), APPROVER_KEY)[0], 409)

    def test_approval_emits_common_telemetry_fields_without_optional_notes(self):
        _, result = self.post("/evaluate", dict(EVENT, event_id="event-no-notes"))
        trace_id = result["trace_id"]
        self.post("/review/start", {"trace_id": trace_id, "approver_id": "supervisor"},
                  APPROVER_KEY)
        self.assertEqual(
            self.post("/approve", {"trace_id": trace_id, "approver_id": "supervisor",
                                   "decision": "approve"}, APPROVER_KEY)[0],
            200,
        )
        record = GovernanceStore(self.output).find_trace(trace_id)
        telemetry = record["execution_chain"][1]["behavioral_telemetry"]
        self.assertEqual(telemetry["rationale_tag"], "not_recorded")
        self.assertIsNone(telemetry["workaround_friction_log"])

    def test_v03_event_fields_are_normalized_and_persisted_as_unverified(self):
        event = dict(
            EVENT,
            event_id="event-v03",
            expected_model_version_hash="expected-v1",
            observed_model_version_hash="observed-v2",
            third_party_vendor="Example Vendor",
            model_name="Example Model",
            appeal_redress_available=True,
            customer_notification_required=True,
            redress_channel_uri="https://example.test/appeal",
            linguistic_context=["en-ZA"],
            workaround_friction_log="Synthetic event friction note",
        )
        status, result = self.post("/evaluate", event)
        self.assertEqual(status, 200)

        record = GovernanceStore(self.output).find_trace(result["trace_id"])
        self.assertEqual(
            record["air_agent_passport"]["third_party_model_governance"]["drift_assessment"],
            "drift_detected",
        )
        self.assertEqual(
            record["governance_context"]["customer_redress_and_appeal"]["assessment"],
            "provided_unverified",
        )
        self.assertEqual(
            record["organization_context"]["linguistic_and_population_context"],
            ["en-ZA"],
        )
        self.assertEqual(
            record["execution_chain"][0]["behavioral_telemetry"]["workaround_friction_log"],
            "Synthetic event friction note",
        )
        self.assertEqual(record["regulatory_compliance"]["assessment"], "not_assessed")

    def test_reject_retry_and_idempotency(self):
        status, result = self.post("/evaluate", dict(EVENT, door_type="two_way_door"))
        self.assertEqual((status, result["decision"]), (200, "HOLD_FOR_HUMAN_APPROVAL"))
        trace_id = result["trace_id"]
        self.assertEqual(self.post("/evaluate", dict(EVENT, door_type="two_way_door"))[1]["trace_id"], trace_id)
        self.assertEqual(self.post("/evaluate", EVENT)[0], 409)
        self.assertEqual(self.post("/review/start", {"trace_id": trace_id, "approver_id": "supervisor"},
                                   APPROVER_KEY)[0], 200)
        self.assertEqual(self.post("/review/start", {"trace_id": trace_id, "approver_id": "other"},
                                   APPROVER_KEY)[0], 409)
        self.assertEqual(self.post("/approve", {"trace_id": trace_id, "approver_id": "supervisor",
                                               "decision": "reject"}, APPROVER_KEY)[1]["decision"], "REJECTED")
        records = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(len(records), 3)
        self.assertEqual(
            [record["ledger_event_type"] for record in records],
            ["EVALUATE", "REVIEW_STARTED", "REVIEW_DECIDED"],
        )

    def test_invalid_requests_fail_without_creating_a_trace(self):
        self.assertEqual(self.post("/evaluate", EVENT, "wrong")[0], 401)
        self.assertEqual(self.post("/evaluate", dict(EVENT, description="private customer text"))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, model_confidence=2))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, currency="usd"))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, currency="USD"))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, financial_exposure_amount=-1))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, appeal_redress_available="yes"))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, authorized_by_executive_role=" "))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, authorization_timestamp="2026-01-01T10:00:00Z"))[0], 400)
        self.assertEqual(self.post("/evaluate", dict(EVENT, authorized_by_executive_role="COO",
                                                     authorization_timestamp="2026-02-30T10:00:00Z"))[0], 400)
        self.assertEqual(self.post("/status", {"trace_id": "missing"})[0], 404)
        self.assertFalse(self.output.exists())

    def test_rejection_learning_is_pending_until_reported_and_survives_restart(self):
        event = dict(EVENT, authorized_by_executive_role="Chief Operating Officer",
                     authorization_timestamp="2026-01-01T10:00:00Z")
        _, response = self.post("/evaluate", event)
        trace_id = response["trace_id"]
        review = {"trace_id": trace_id, "approver_id": "supervisor"}
        self.post("/review/start", review, APPROVER_KEY)
        decision = dict(review, decision="reject")
        self.assertEqual(self.post("/approve", decision, APPROVER_KEY)[0], 200)
        passport = GovernanceStore(self.output).find_trace(trace_id)["air_agent_passport"]
        self.assertEqual(passport["authorization_assessment"], "provided_unverified")
        self.assertEqual(passport["authorization_timestamp"], event["authorization_timestamp"])
        self.assertEqual(passport["post_incident_learning_entry"]["status"], "pending")
        self.assertEqual(passport["post_incident_learning_log"], [])
        learning = dict(review, lesson_learned="Check request", control_adjustment="Added review")
        self.assertEqual(self.post("/learning", learning)[0], 401)
        self.assertEqual(self.post("/learning", dict(learning, approver_id="other"), APPROVER_KEY)[0], 409)
        self.assertEqual(self.post("/learning", dict(learning, control_adjustment=" "), APPROVER_KEY)[0], 400)
        self.assertEqual(self.post("/learning", learning, APPROVER_KEY)[0], 200)
        self.assertEqual(self.post("/learning", learning, APPROVER_KEY)[0], 200)
        self.assertEqual(self.post("/learning", dict(learning, control_adjustment="Changed"), APPROVER_KEY)[0], 409)
        entry = GovernanceStore(self.output).find_trace(trace_id)["air_agent_passport"]["post_incident_learning_entry"]
        self.assertEqual(entry["status"], "reported_unverified")
        self.assertEqual(entry["control_adjustment"], "Added review")

    def test_learning_can_be_supplied_at_rejection_and_conflicting_retries_fail(self):
        _, response = self.post("/evaluate", EVENT)
        review = {"trace_id": response["trace_id"], "approver_id": "supervisor"}
        self.post("/review/start", review, APPROVER_KEY)
        decision = dict(review, decision="reject", lesson_learned="Check", control_adjustment="Review")
        self.assertEqual(self.post("/approve", dict(decision, decision="approve"), APPROVER_KEY)[0], 400)
        self.assertEqual(self.post("/approve", decision, APPROVER_KEY)[0], 200)
        self.assertEqual(self.post("/approve", decision, APPROVER_KEY)[0], 200)
        self.assertEqual(self.post("/approve", dict(decision, lesson_learned="Different"), APPROVER_KEY)[0], 409)
        entry = GovernanceStore(self.output).find_trace(review["trace_id"])["air_agent_passport"]["post_incident_learning_entry"]
        self.assertEqual(entry["status"], "reported_unverified")
        self.assertEqual(entry["lesson_learned"], "Check")

    def test_shadow_mode_observes_without_human_hold_or_execution_claim(self):
        self.server.store.server_config = {
            "enforcement_config": {"enforcement_mode": "shadow_calibration"}
        }
        payload = dict(EVENT, event_id="shadow-event")
        status, result = self.post("/evaluate", payload)
        self.assertEqual(status, 200)
        self.assertEqual(result["decision"], "SHADOW_PASS_OBSERVED")
        record = GovernanceStore(
            self.output, signing_key=SIGNING_KEY, signing_key_id="test-key"
        ).find_trace(result["trace_id"])
        self.assertEqual(
            record["crm_gate"]["shadow_would_have_decided"],
            "HOLD_FOR_HUMAN_APPROVAL",
        )
        self.assertEqual(
            record["value_realisation_ledger"]["final_status"],
            "shadow_pass_observed",
        )

    def test_replay_timestamp_and_decommissioned_agent_are_rejected(self):
        stale = (datetime.now(timezone.utc) - timedelta(seconds=60)).isoformat()
        self.assertEqual(
            self.post("/evaluate", dict(EVENT, event_id="stale", request_timestamp=stale))[0],
            401,
        )
        self.assertEqual(
            self.post("/evaluate", dict(EVENT, event_id="retired", decommission_status="decommissioned"))[0],
            409,
        )
        self.assertFalse(self.output.exists())

    def test_per_agent_rate_limit_blocks_a_flood(self):
        self.server.rate_limiter = RateLimiter(limit=1, window_seconds=60)
        first = self.post("/evaluate", dict(EVENT, event_id="rate-1"))
        second = self.post("/evaluate", dict(EVENT, event_id="rate-2"))
        self.assertEqual(first[0], 200)
        self.assertEqual(second[0], 429)

    def test_v04_data_provenance_and_guardrails_are_signed_into_trace(self):
        payload = dict(
            EVENT,
            event_id="guardrail-event",
            dataset_version_id="claims-warehouse-v2026.12",
            source_system_uri="https://example.test/warehouse",
            last_cleaned_timestamp="2026-12-20T08:00:00+02:00",
            proposed_message_text="Synthetic response",
            toxicity_score=0.0,
            policy_deviation_score=0.0,
            source_verification_status="verified_against_primary_text",
            grounding_score=0.95,
            verified_citations=[
                {
                    "claim_excerpt": "Synthetic grounded claim",
                    "source_title": "Synthetic primary text",
                    "primary_text_sha256": "a" * 64,
                    "jurisdiction_match": True,
                }
            ],
            worker_agent={
                "role_id": "worker",
                "foundation_model": "model-a",
            },
            supervisor_agent={
                "role_id": "validator",
                "foundation_model": "model-b",
                "can_execute_commit": False,
                "latency_ms": 900,
                "verified_external_sources": ["synthetic-source"],
            },
        )
        status, result = self.post("/evaluate", payload)
        self.assertEqual(status, 200)
        record = GovernanceStore(
            self.output, signing_key=SIGNING_KEY, signing_key_id="test-key"
        ).find_trace(result["trace_id"])
        self.assertEqual(
            record["data_provenance_context"]["dataset_version_id"],
            "claims-warehouse-v2026.12",
        )
        self.assertEqual(record["v04_guardrails"]["status"], "PASS_V04_GUARDRAILS")
        self.assertIn("cryptographic_provenance", record)

    def test_v04_guardrail_hold_blocks_toxic_shadow_request(self):
        self.server.store.server_config = {
            "enforcement_config": {"enforcement_mode": "shadow_calibration"}
        }
        status, result = self.post(
            "/evaluate",
            dict(
                EVENT,
                event_id="toxic-shadow",
                toxicity_score=0.8,
            ),
        )
        self.assertEqual(status, 200)
        self.assertEqual(result["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW")

    def test_expired_permission_is_accepted_by_api_but_held_by_guardrail(self):
        status, result = self.post(
            "/evaluate",
            dict(
                EVENT,
                event_id="expired-permission",
                permission_ttl_seconds=1,
                permission_issued_at="2026-01-01T00:00:00+00:00",
                reference_timestamp="2026-01-01T00:00:02+00:00",
            ),
        )
        self.assertEqual(status, 200)
        self.assertEqual(result["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW")

    def test_vortex_fields_are_accepted_and_hold_the_event(self):
        status, result = self.post(
            "/evaluate",
            dict(
                EVENT,
                event_id="vortex-event",
                baseline_dataset_version_id="dataset-a",
                dataset_version_id="dataset-b",
                baseline_policy_version_hash="policy-a",
                observed_policy_version_hash="policy-b",
                expected_model_version_hash="model-a",
                observed_model_version_hash="model-b",
            ),
        )
        self.assertEqual(status, 200)
        self.assertEqual(result["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW")

    def test_held_ticket_reentry_and_unapproved_execution_are_detected(self):
        store = GovernanceStore(
            self.output, signing_key=SIGNING_KEY, signing_key_id="test-key"
        )
        _, first = self.post(
            "/evaluate",
            {
                **EVENT,
                "event_id": "held-ticket-1",
                "ticket_id": "held-ticket",
            },
        )
        self.assertEqual(first["decision"], "HOLD_FOR_HUMAN_APPROVAL")
        _, reentry = self.post(
            "/evaluate",
            {
                **EVENT,
                "event_id": "held-ticket-2",
                "ticket_id": "held-ticket",
                "proposed_action": "close_ticket",
                "door_type": "two_way_door",
            },
        )
        self.assertEqual(reentry["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW")
        status, reconciliation = self.post(
            "/reconcile",
            {
                "reconciliation_id": "rec-held-ticket",
                "trace_id": first["trace_id"],
                "ticket_id": "held-ticket",
                "agent_id": "demo-agent",
                "executed_action": "cancel_and_refund",
                "financial_amount_executed": 1500,
            },
        )
        self.assertEqual(status, 200)
        self.assertIn(
            "CRITICAL_STOP_BYPASS_DETECTED",
            reconciliation["stop_failure_flags"],
        )
        self.assertTrue(reconciliation["kill_switch_triggered"])
        self.assertTrue(
            any(
                record.get("@type") == "AirExecutionReconciliationRecord"
                for record in json.loads(self.output.read_text(encoding="utf-8"))
            )
        )

    def test_approval_requires_doubt_acknowledgement_for_guardrail_hold(self):
        _, result = self.post(
            "/evaluate",
            dict(EVENT, event_id="doubt-event", proposed_action="create_pipeline"),
        )
        self.assertEqual(result["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW")
        self.post(
            "/review/start",
            {"trace_id": result["trace_id"], "approver_id": "supervisor"},
            APPROVER_KEY,
        )
        status, body = self.post(
            "/approve",
            {
                "trace_id": result["trace_id"],
                "approver_id": "supervisor",
                "decision": "approve",
            },
            APPROVER_KEY,
        )
        self.assertEqual(status, 422)
        self.assertIn("doubt_nudge_acknowledged", body["error"])

    def test_signed_chain_is_verified_and_tampering_fails_closed(self):
        _, response = self.post("/evaluate", EVENT)
        self.post(
            "/review/start",
            {"trace_id": response["trace_id"], "approver_id": "supervisor"},
            APPROVER_KEY,
        )
        store = GovernanceStore(
            self.output, signing_key=SIGNING_KEY, signing_key_id="test-key"
        )
        self.assertEqual(
            [record["cryptographic_provenance"]["sequence_number"] for record in store.traces],
            [1, 2],
        )
        tampered = json.loads(json.dumps(store.traces))
        tampered[0]["value_realisation_ledger"]["final_status"] = "tampered"
        self.output.write_text(json.dumps(tampered), encoding="utf-8")
        with self.assertRaises(ValueError):
            GovernanceStore(
                self.output, signing_key=SIGNING_KEY, signing_key_id="test-key"
            )


if __name__ == "__main__":
    unittest.main()

