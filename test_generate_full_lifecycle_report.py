import json
import tempfile
import unittest
from pathlib import Path

from generate_full_lifecycle_report import compute_metrics, load_traces


class FullLifecycleReportTests(unittest.TestCase):
    def test_trace_metrics_are_data_driven_and_missing_is_not_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonld"
            path.write_text(
                json.dumps(
                    [
                        {
                            "trace_id": "sample-1",
                            "organization_context": {"org_id": "Synthetic Org"},
                            "silk_diagnostic_baseline": {
                                "human_readiness_index": 0.6,
                                "ai_enterprise_debt_score": 0.7,
                            },
                            "pre_deployment_readiness_gate": {
                                "gate_status": "GO_APPROVED_FOR_DEPLOYMENT",
                                "data_readiness_audit": {
                                    "data_completeness_score": 0.9
                                },
                            },
                            "execution_chain": [{"daci_role": "driver"}],
                            "value_realisation_ledger": {
                                "currency": "ZAR",
                                "pcr_opportunity_minutes_saved": 0,
                                "value_leakage_prevented": 0,
                                "rework_ai_debt_minutes": 0,
                                "hourly_fully_loaded_cost": 100,
                                "final_status": "pending_human_review",
                            },
                            "crm_gate": {"event_id": "evt-1"},
                        }
                    ]
                ),
                encoding="utf-8",
            )
            metrics = compute_metrics(load_traces(path))
        self.assertEqual(metrics["readiness_rate"], 1.0)
        self.assertEqual(metrics["ai_debt"], 0.7)
        self.assertEqual(metrics["fallback_rate"], None)
        self.assertEqual(metrics["median_review"], None)
        self.assertEqual(metrics["net_value"], 0.0)
        self.assertEqual(metrics["currency"], "ZAR")
        self.assertIn("verified_controls", metrics["evidence_coverage_summary"])

    def test_latest_signed_transition_is_not_double_counted(self):
        first = {
            "trace_id": "trace-1",
            "cryptographic_provenance": {"sequence_number": 1},
            "execution_chain": [{"daci_role": "driver"}],
            "value_realisation_ledger": {
                "pcr_opportunity_minutes_saved": 0,
                "value_leakage_prevented": 0,
                "rework_ai_debt_minutes": 0,
                "hourly_fully_loaded_cost": 100,
                "final_status": "pending_human_review",
            },
        }
        second = dict(first, cryptographic_provenance={"sequence_number": 2})
        metrics = compute_metrics([first, second])
        self.assertEqual(metrics["records"], 1)
        self.assertEqual(metrics["ledger_records"], 2)


if __name__ == "__main__":
    unittest.main()

