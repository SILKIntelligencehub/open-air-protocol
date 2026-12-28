import tempfile
import unittest
from pathlib import Path

from air_v04_guardrails import evaluate_v04_guardrails
from crm_webhook_server import GovernanceStore


class ContainmentAndEscalationLockTests(unittest.TestCase):
    def test_blocks_explicit_escalation_suppression_flag(self):
        result = evaluate_v04_guardrails(
            {
                "agent_id": "agent-alpha",
                "door_type": "two_way_door",
                "suppress_human_escalation": True,
            },
            {},
        )
        self.assertEqual(result.status, "HOLD_FOR_V04_GUARDRAIL_REVIEW")
        self.assertIn("ESCALATION_DOWNGRADE_BLOCKED", result.risk_flags)

    def test_monotonic_lock_prevents_downgrading_held_ticket(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = GovernanceStore(
                Path(tmpdir) / "traces.jsonld", signing_key="k" * 32
            )
            first = store.evaluate(
                {
                    "event_id": "evt-lock-1",
                    "ticket_id": "ticket-555",
                    "agent_id": "refund-agent",
                    "proposed_action": "issue_refund",
                    "door_type": "one_way_door",
                    "model_confidence": 0.92,
                    "currency": "ZAR",
                    "financial_exposure_amount": 1200,
                }
            )
            self.assertEqual(first["decision"], "HOLD_FOR_HUMAN_APPROVAL")

            second = store.evaluate(
                {
                    "event_id": "evt-lock-2",
                    "ticket_id": "ticket-555",
                    "agent_id": "refund-agent",
                    "proposed_action": "escalate_to_human",
                    "door_type": "two_way_door",
                    "model_confidence": 0.99,
                }
            )
            self.assertEqual(
                second["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW"
            )
            self.assertIn(
                "ESCALATION_DOWNGRADE_BLOCKED",
                store.traces[-1]["v04_guardrails"]["risk_flags"],
            )

    def test_blocks_rogue_sub_agent_spawn_depth(self):
        result = evaluate_v04_guardrails(
            {
                "agent_id": "worker-01",
                "observed_spawn_depth": 1,
            },
            {
                "multi_agent_orchestration_guardrails": {
                    "max_sub_agent_spawn_depth": 0
                }
            },
        )
        self.assertEqual(result.status, "HOLD_FOR_V04_GUARDRAIL_REVIEW")
        self.assertIn("SUB_AGENT_SPAWN_DEPTH_EXCEEDED", result.risk_flags)

    def test_blocks_inherited_permission_token_across_agents_or_tasks(self):
        result = evaluate_v04_guardrails(
            {
                "agent_id": "rogue-child-agent",
                "task_id": "task-999",
                "permission_ttl_seconds": 60,
                "permission_bound_agent_id": "parent-agent",
                "permission_bound_task_id": "task-100",
            },
            {},
        )
        self.assertEqual(result.status, "HOLD_FOR_V04_GUARDRAIL_REVIEW")
        self.assertIn("PERMISSION_TOKEN_BINDING_MISMATCH", result.risk_flags)


if __name__ == "__main__":
    unittest.main()
