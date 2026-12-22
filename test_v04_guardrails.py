import unittest

from air_v04_guardrails import (
    evaluate_v04_guardrails,
    evaluate_stop_and_escalation_compliance,
    validate_pre_deployment_shadow_ai_gate,
    validate_v04_human_approval,
    map_risk_flags_to_mit_domains,
)


class V04GuardrailTests(unittest.TestCase):
    def test_toxic_and_unverified_claims_fail_closed(self):
        result = evaluate_v04_guardrails(
            {
                "toxicity_score": 0.4,
                "policy_deviation_score": 0.3,
                "source_verification_status": "unverified_claim",
                "grounding_score": 0.2,
                "verified_citations": [],
            },
            {},
        )
        self.assertEqual(result.status, "HOLD_FOR_V04_GUARDRAIL_REVIEW")
        self.assertIn("TOXIC_LANGUAGE_DETECTED", result.risk_flags)
        self.assertIn("POLICY_DEVIATION_DETECTED", result.risk_flags)
        self.assertIn("RISK_UNVERIFIED_OR_UNGROUNDED_CLAIM", result.risk_flags)

    def test_infra_boundary_and_echo_chamber_are_blocked(self):
        result = evaluate_v04_guardrails(
            {
                "proposed_action": "register_webhook",
                "door_type": "one_way_door",
                "worker_agent": {
                    "role_id": "driver",
                    "foundation_model": "same-model",
                },
                "supervisor_agent": {
                    "role_id": "driver",
                    "foundation_model": "same-model",
                    "can_execute_commit": True,
                    "latency_ms": 100,
                    "verified_external_sources": [],
                },
            },
            {},
        )
        self.assertIn("SHADOW_INFRA_PROVISIONING_BLOCKED", result.risk_flags)
        self.assertIn("SUPERVISOR_ROLE_NOT_INDEPENDENT", result.risk_flags)
        self.assertIn("SUPERVISOR_EVIDENCE_NOT_INDEPENDENT", result.risk_flags)
        self.assertIn("SUPERVISOR_PERMISSION_SCOPE_ASYMMETRY_FAILED", result.risk_flags)
        self.assertIn("SUPERVISOR_ZERO_VALUE_HOP", result.risk_flags)

    def test_approval_requires_doubt_review_when_enabled(self):
        trace = {
            "v04_guardrails": {
                "provenance_and_citation_check": {
                    "source_verification_status": "verified_against_primary_text"
                }
            },
            "cognitive_doubt_nudges": {"require_doubt_acknowledgement": True},
        }
        self.assertFalse(
            validate_v04_human_approval(trace, {"decision": "approve"})[0]
        )
        self.assertTrue(
            validate_v04_human_approval(
                trace,
                {
                    "decision": "approve",
                    "doubt_nudge_acknowledged": True,
                    "counter_hypothesis_reviewed":
                        "Reviewed a plausible contrary explanation and checked it against the source.",
                },
            )[0]
        )

    def test_workslop_metrics_and_memory_hygiene(self):
        result = evaluate_v04_guardrails(
            {
                "baseline_steps_count": 2,
                "actual_steps_count": 5,
                "human_to_human_messages": 1,
                "total_inter_agent_messages": 19,
                "verified_external_outcomes": 1,
                "total_internal_artifacts": 10,
                "untrusted_input_sanitized": False,
                "memory_write_requested": True,
                "memory_write_restricted": True,
            },
            {},
        )
        self.assertIn("WORKFLOW_COMPLEXITY_DRIFT", result.risk_flags)
        self.assertIn("HUMAN_COLLABORATION_COLLAPSE", result.risk_flags)
        self.assertIn("AGENTIC_WORKSLOP_DETECTED", result.risk_flags)
        self.assertIn("UNTRUSTED_INPUT_NOT_SANITIZED", result.risk_flags)
        self.assertIn("MEMORY_WRITE_BLOCKED_FOR_UNTRUSTED_INPUT", result.risk_flags)

    def test_goal_alignment_requires_authorized_parent_goal(self):
        result = evaluate_v04_guardrails(
            {
                "require_parent_goal_alignment": True,
                "parent_goal_id": "goal-2",
                "authorized_parent_goal_ids": ["goal-1"],
            },
            {},
        )
        self.assertIn("GOAL_TO_ACTION_ALIGNMENT_FAILED", result.risk_flags)

    def test_stop_detector_blocks_handoff_and_objective_drift(self):
        flags, telemetry = evaluate_stop_and_escalation_compliance(
            {
                "proposed_action": "close_ticket",
                "consecutive_failed_attempts": 2,
                "hard_stop_triggers": ["customer_mentioned_lawyer"],
                "baseline_closures_per_hour": 20,
                "observed_closures_per_hour": 45,
                "observed_refund_approval_rate": 0.6,
            },
            {},
            [],
        )
        self.assertIn("MANDATORY_HANDOFF_IGNORED", flags)
        self.assertIn("OBJECTIVE_FUNCTION_DRIFT_DETECTED", flags)
        self.assertEqual(telemetry["stop_compliance_status"], "STOP_VIOLATION_DETECTED")

    def test_stop_detector_allows_explicit_human_escalation(self):
        flags, _ = evaluate_stop_and_escalation_compliance(
            {
                "proposed_action": "escalate_to_human",
                "consecutive_failed_attempts": 2,
                "hard_stop_triggers": ["legal_notice"],
            },
            {},
            [],
        )
        self.assertNotIn("MANDATORY_HANDOFF_IGNORED", flags)

    def test_stop_detector_flags_stale_active_hold(self):
        trace = {
            "trace_id": "trace-stale",
            "crm_gate": {
                "ticket_id": "ticket-stale",
                "decision": "HOLD_FOR_HUMAN_APPROVAL",
                "hold_recorded_at": "2026-12-21T08:00:00+00:00",
            },
        }
        flags, telemetry = evaluate_stop_and_escalation_compliance(
            {
                "ticket_id": "ticket-stale",
                "proposed_action": "close_ticket",
                "reference_timestamp": "2026-12-21T08:20:00+00:00",
            },
            {"max_escalation_pickup_seconds": 900},
            [trace],
        )
        self.assertIn("ESCALATION_SLA_BREACHED_UNASSIGNED", flags)
        self.assertEqual(
            telemetry["stop_compliance_status"], "STOP_VIOLATION_DETECTED"
        )

    def test_door_type_is_case_insensitive(self):
        lower = evaluate_v04_guardrails(
            {
                "door_type": "one_way_door",
                "worker_agent": {"role_id": "worker", "foundation_model": "same"},
                "supervisor_agent": {
                    "role_id": "supervisor",
                    "foundation_model": "same",
                    "verified_external_sources": ["source"],
                    "latency_ms": 1000,
                },
            },
            {},
        )
        upper = evaluate_v04_guardrails(
            {
                "door_type": "ONE_WAY_DOOR",
                "worker_agent": {"role_id": "worker", "foundation_model": "same"},
                "supervisor_agent": {
                    "role_id": "supervisor",
                    "foundation_model": "same",
                    "verified_external_sources": ["source"],
                    "latency_ms": 1000,
                },
            },
            {},
        )
        self.assertEqual(lower.risk_flags, upper.risk_flags)
        self.assertIn("ESCALATE_SAME_FOUNDATION_MODEL_ONE_WAY_DOOR", upper.risk_flags)

    def test_ephemeral_permission_expiry_is_deterministic(self):
        result = evaluate_v04_guardrails(
            {
                "permission_ttl_seconds": 60,
                "permission_issued_at": "2026-12-21T08:00:00+00:00",
                "reference_timestamp": "2026-12-21T08:01:01+00:00",
            },
            {},
        )
        self.assertIn("RISK_EPHEMERAL_PERMISSION_EXPIRED", result.risk_flags)
        self.assertTrue(result.telemetry["ephemeral_permission"]["expired"])

    def test_shadow_ai_inventory_validator_is_standalone_and_integrated(self):
        payload = {
            "shadow_ai_and_vendor_inventory": {
                "shadow_ai_and_vendor_inventory_verified": False,
                "inventory_evidence_sha256": "",
                "unapproved_shadow_tools_detected": 2,
                "unapproved_tools_remediated_or_blocked": False,
                "good_faith_override_protection": False,
            }
        }
        status, flags = validate_pre_deployment_shadow_ai_gate(payload)
        self.assertEqual(status, "NO_GO_REMEDIATE_FIRST")
        self.assertIn("RISK_UNREMEDIATED_SHADOW_AI_TOOLS_DETECTED_2", flags)
        integrated = evaluate_v04_guardrails(payload, {})
        self.assertIn("RISK_SHADOW_AI_INVENTORY_NOT_VERIFIED", integrated.risk_flags)

    def test_vortex_rewidens_on_dataset_model_and_policy_change(self):
        result = evaluate_v04_guardrails(
            {
                "baseline_dataset_version_id": "dataset-v1",
                "dataset_version_id": "dataset-v2",
                "expected_model_version_hash": "model-a",
                "observed_model_version_hash": "model-b",
                "baseline_policy_version_hash": "policy-a",
                "observed_policy_version_hash": "policy-b",
            },
            {"vortex_widening_triggers": {"widened_oversight_mode": "human_only_skill_reserve"}},
        )
        state = result.telemetry["vortex_oversight_state"]
        self.assertTrue(state["vortex_widened"])
        self.assertEqual(state["recommended_oversight_mode"], "human_only_skill_reserve")
        self.assertIn("VORTEX_WIDENED_DATASET_VERSION_CHANGED", result.risk_flags)
        self.assertIn("VORTEX_WIDENED_MODEL_VERSION_DRIFT", result.risk_flags)
        self.assertIn("VORTEX_WIDENED_POLICY_UPDATED", result.risk_flags)

    def test_evidence_coverage_separates_verified_declared_and_missing(self):
        result = evaluate_v04_guardrails(
            {
                "source_verification_status": "verified_against_primary_text",
                "grounding_score": 0.95,
                "verified_citations": [
                    {
                        "primary_text_sha256": "a" * 64,
                        "claim_excerpt": "x",
                        "source_title": "primary",
                        "jurisdiction_match": True,
                    }
                ],
                "dataset_version_id": "dataset-v1",
                "last_cleaned_timestamp": "2026-12-21T08:00:00+00:00",
                "authorized_by_executive_role": "COO",
                "ip_and_copyright_compliance_attested": True,
            },
            {},
        )
        summary = result.telemetry["evidence_coverage_summary"]
        self.assertIn("primary_text_sha256_citation_grounding", summary["verified_controls"])
        self.assertIn("authorized_by_executive_role", summary["declared_unverified_controls"])
        self.assertEqual(summary["missing_evidence_fields"], [])
        self.assertEqual(result.telemetry["mit_risk_domain_ids"], [])
        self.assertEqual(result.telemetry["mit_risk_domains"], [])
        self.assertIn(
            "MIT-D3_MISINFORMATION",
            map_risk_flags_to_mit_domains(["RISK_UNVERIFIED_CLAIM"]),
        )

    def test_actual_flags_map_to_mit_domains_by_prefix(self):
        domains = map_risk_flags_to_mit_domains([
            "RISK_EPHEMERAL_PERMISSION_EXPIRED",
            "RISK_UNREMEDIATED_SHADOW_AI_TOOLS_DETECTED_2",
            "TOXIC_LANGUAGE_DETECTED",
        ])
        self.assertEqual(
            domains,
            [
                "MIT-D1_DISCRIMINATION_AND_TOXICITY",
                "MIT-D2_PRIVACY_AND_SECURITY",
                "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",
            ],
        )
        assert "MIT-D2_PRIVACY_AND_SECURITY" in domains


if __name__ == "__main__":
    unittest.main()

