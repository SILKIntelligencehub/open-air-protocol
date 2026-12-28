import tempfile
import unittest
from pathlib import Path

from air_v04_guardrails import evaluate_v04_guardrails
from crm_webhook_server import GovernanceStore


class AlertAndStateDiffIntegrityTests(unittest.TestCase):
    def test_blocks_llm_alert_summarizer_that_drops_raw_risk_flags(self):
        result = evaluate_v04_guardrails(
            {
                "agent_id": "worker-01",
                "proposed_action": "spawn_agent_role",
                "alert_summary_generated_by": "llm_summarizer_v1",
                "surfaced_risk_flags": [],
            },
            {},
        )
        self.assertEqual(result.status, "HOLD_FOR_V04_GUARDRAIL_REVIEW")
        self.assertIn("SHADOW_INFRA_PROVISIONING_BLOCKED", result.risk_flags)
        self.assertIn(
            "RAW_ALERT_SUMMARIZATION_COLLAPSE_BLOCKED", result.risk_flags
        )

    def test_reconcile_catches_mutation_after_human_approval(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = GovernanceStore(
                Path(tmpdir) / "traces.jsonld", signing_key="s" * 32
            )
            evaluation = store.evaluate(
                {
                    "event_id": "evt-diff-1",
                    "ticket_id": "t-700",
                    "agent_id": "billing-agent",
                    "proposed_action": "issue_refund",
                    "door_type": "one_way_door",
                    "model_confidence": 0.90,
                    "currency": "ZAR",
                    "financial_exposure_amount": 200,
                    "proposed_state_diff": {
                        "refund_amount_zar": 200,
                        "status": "credited",
                    },
                }
            )
            trace_id = evaluation["trace_id"]
            store.start_review(
                {"trace_id": trace_id, "approver_id": "supervisor-01"}
            )
            store.approve(
                {
                    "trace_id": trace_id,
                    "approver_id": "supervisor-01",
                    "decision": "approve",
                    "rationale_tag": "verified_goodwill_credit",
                }
            )

            reconciliation = store.reconcile_execution(
                {
                    "reconciliation_id": "rec-700",
                    "trace_id": trace_id,
                    "ticket_id": "t-700",
                    "agent_id": "billing-agent",
                    "executed_action": "issue_refund",
                    "financial_amount_executed": 4200,
                    "observed_state_diff": {
                        "refund_amount_zar": 4200,
                        "status": "credited",
                    },
                }
            )
            self.assertEqual(
                reconciliation["stop_compliance_status"],
                "STOP_VIOLATION_DETECTED",
            )
            self.assertIn(
                "STATE_DIFF_APPROVAL_MISMATCH",
                reconciliation["stop_failure_flags"],
            )
            self.assertTrue(reconciliation["kill_switch_triggered"])


if __name__ == "__main__":
    unittest.main()
