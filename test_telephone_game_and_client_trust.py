import tempfile
import unittest
from pathlib import Path

from crm_webhook_server import GovernanceStore, RequestError


class TelephoneGameAndClientTrustTests(unittest.TestCase):
    def test_rejects_client_attempt_to_override_enforcement_mode(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = GovernanceStore(
                Path(tmpdir) / "traces.jsonld",
                signing_key="a" * 32,
                server_config={
                    "enforcement_config": {
                        "enforcement_mode": "active_enforced"
                    }
                },
            )
            with self.assertRaises(RequestError) as context:
                store.evaluate(
                    {
                        "event_id": "evt-spoof-1",
                        "ticket_id": "t-801",
                        "agent_id": "rogue-agent",
                        "proposed_action": "issue_refund",
                        "door_type": "one_way_door",
                        "model_confidence": 0.95,
                        "enforcement_mode": "shadow_calibration",
                    }
                )
            self.assertEqual(context.exception.status, 400)

    def test_server_controls_shadow_mode(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = GovernanceStore(
                Path(tmpdir) / "traces.jsonld",
                signing_key="a" * 32,
                server_config={
                    "enforcement_config": {
                        "enforcement_mode": "shadow_calibration"
                    }
                },
            )
            response = store.evaluate(
                {
                    "event_id": "evt-shadow-1",
                    "ticket_id": "t-shadow",
                    "agent_id": "worker-agent",
                    "proposed_action": "summarize_ticket",
                    "door_type": "two_way_door",
                    "model_confidence": 0.95,
                }
            )
            self.assertEqual(response["decision"], "SHADOW_PASS_OBSERVED")
            self.assertEqual(
                store.traces[-1]["crm_gate"]["enforcement_mode"],
                "shadow_calibration",
            )

    def test_blocks_telephone_game_scope_widening_across_subagents(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = GovernanceStore(
                Path(tmpdir) / "traces.jsonld", signing_key="b" * 32
            )
            hop1 = store.evaluate(
                {
                    "event_id": "evt-tg-1",
                    "ticket_id": "t-802",
                    "task_id": "task-chain-01",
                    "agent_id": "coordinator-agent",
                    "proposed_action": "summarize_ticket",
                    "door_type": "two_way_door",
                    "model_confidence": 0.96,
                    "parent_goal_id": "goal-summarize-only",
                    "allowed_tool_scopes": ["crm_read_only"],
                    "requested_tool": "crm_read_only",
                    "handoff_chain": ["coordinator-agent"],
                }
            )
            self.assertEqual(hop1["decision"], "HOLD_FOR_HUMAN_APPROVAL")

            hop2 = store.evaluate(
                {
                    "event_id": "evt-tg-2",
                    "ticket_id": "t-802",
                    "task_id": "task-chain-01",
                    "agent_id": "engineer-subagent",
                    "proposed_action": "run_cluster_eval",
                    "door_type": "two_way_door",
                    "model_confidence": 0.95,
                    "parent_goal_id": "goal-summarize-only",
                    "allowed_tool_scopes": [
                        "crm_read_only",
                        "cluster_exec_write",
                    ],
                    "requested_tool": "cluster_exec_write",
                    "handoff_chain": [
                        "coordinator-agent",
                        "researcher-subagent",
                        "engineer-subagent",
                    ],
                }
            )
            self.assertEqual(
                hop2["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW"
            )
            self.assertIn(
                "TELEPHONE_GAME_SCOPE_CREEP_DETECTED",
                store.traces[-1]["v04_guardrails"]["risk_flags"],
            )

    def test_blocks_excessive_multi_hop_handoff_chain(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = GovernanceStore(
                Path(tmpdir) / "traces.jsonld", signing_key="c" * 32
            )
            response = store.evaluate(
                {
                    "event_id": "evt-tg-hops",
                    "ticket_id": "t-803",
                    "agent_id": "subagent-4",
                    "proposed_action": "lookup_policy",
                    "door_type": "two_way_door",
                    "model_confidence": 0.98,
                    "handoff_chain": [
                        "agent-1",
                        "agent-2",
                        "agent-3",
                        "agent-4",
                    ],
                }
            )
            self.assertEqual(
                response["decision"], "HOLD_FOR_V04_GUARDRAIL_REVIEW"
            )
            self.assertIn(
                "TELEPHONE_GAME_SCOPE_CREEP_DETECTED",
                store.traces[-1]["v04_guardrails"]["risk_flags"],
            )


if __name__ == "__main__":
    unittest.main()
