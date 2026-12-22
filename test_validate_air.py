import unittest
from pathlib import Path

from validate_air import OpenAirGovernanceEngine, validate_currency_code


class GovernanceEngineV03Tests(unittest.TestCase):
    def setUp(self):
        self.engine = OpenAirGovernanceEngine({
            "org_id": "test-org",
            "industry": "BPO",
            "geography": "South Africa",
            "human_readiness_index": 0.6,
            "ai_enterprise_debt_score": 0.5,
            "debt_classification": "Moderate Enterprise Debt",
            "decision_debt": 0.4,
            "agentic_ai_debt": 0.5,
            "governance_debt": 0.5,
            "architecture_debt": 0.2,
            "transformation_debt": 0.4,
        })

    def make_event(self, **overrides):
        event = {
            "trace_id": "trace-001",
            "agent_id": "test-agent",
            "proposed_action": "review_test_case",
            "door_type": "two_way_door",
            "model_confidence": 0.95,
        }
        event.update(overrides)
        return event

    def test_risk_score_includes_architecture_and_transformation_debt(self):
        risk = self.engine.compute_air_risk_score(0.5, 0.5, 0.5)

        self.assertEqual(risk["debt_adjusted_air_risk_score"], 0.59)

    def test_model_drift_redress_and_friction_are_recorded_without_compliance_claim(self):
        trace = self.engine.evaluate_crm_event(
            self.make_event(
                expected_model_version_hash="expected-v1",
                observed_model_version_hash="observed-v2",
                third_party_vendor="Example Vendor",
                model_name="Example Model",
                appeal_redress_available=True,
                customer_notification_required=True,
                redress_channel_uri="https://example.test/appeal",
                linguistic_context=["en-ZA"],
                workaround_friction_log="Synthetic test friction note",
            )
        )

        passport = trace["air_agent_passport"]
        self.assertEqual(
            passport["third_party_model_governance"]["drift_assessment"],
            "drift_detected",
        )
        self.assertIn(
            "THIRD_PARTY_MODEL_VERSION_DRIFT",
            trace["execution_chain"][0]["escalation_reasons"],
        )
        self.assertEqual(
            trace["governance_context"]["customer_redress_and_appeal"]["assessment"],
            "provided_unverified",
        )
        self.assertEqual(
            trace["execution_chain"][0]["behavioral_telemetry"]["workaround_friction_log"],
            "Synthetic test friction note",
        )
        self.assertEqual(trace["regulatory_compliance"]["assessment"], "not_assessed")
        self.assertEqual(
            trace["organization_context"]["linguistic_and_population_context"],
            ["en-ZA"],
        )

    def test_incomplete_model_version_comparison_escalates(self):
        trace = self.engine.evaluate_crm_event(
            self.make_event(expected_model_version_hash="expected-v1")
        )

        self.assertEqual(
            trace["air_agent_passport"]["third_party_model_governance"]["drift_assessment"],
            "comparison_incomplete",
        )
        self.assertIn(
            "THIRD_PARTY_MODEL_VERSION_COMPARISON_INCOMPLETE",
            trace["execution_chain"][0]["escalation_reasons"],
        )
        self.assertEqual(
            trace["governance_context"]["customer_redress_and_appeal"]["assessment"],
            "not_provided",
        )

    def test_financial_ledger_and_summary_use_neutral_keys_and_configured_currency(self):
        trace = self.engine.evaluate_crm_event(
            self.make_event(
                currency="ZAR",
                financial_exposure_amount=4200,
                human_review={
                    "decision": "override_and_reject_ai",
                    "review_duration_seconds": 20,
                },
            )
        )
        ledger = trace["value_realisation_ledger"]

        self.assertEqual(ledger["currency"], "ZAR")
        self.assertEqual(ledger["financial_exposure_amount"], 4200)
        self.assertEqual(ledger["value_leakage_prevented"], 4200)
        self.assertIn(
            "FINANCIAL_LIMIT_EXCEEDED_ZAR4200.00>ZAR500.00",
            trace["execution_chain"][0]["escalation_reasons"],
        )
        summary = self.engine.generate_executive_summary()
        self.assertEqual(summary["currency"], "ZAR")
        self.assertEqual(summary["hourly_fully_loaded_cost"], 220.0)
        self.assertEqual(summary["value_leakage_prevented"], 4200)
        self.assertNotIn("value_leakage_prevented_zar", summary)

    def test_currency_configuration_and_iso_code_shape(self):
        configured = OpenAirGovernanceEngine.from_silk_csv(
            str(Path(__file__).with_name("missing-baseline.csv"))
        )

        self.assertEqual(configured.baseline["currency"], "ZAR")
        self.assertEqual(configured.baseline["hourly_fully_loaded_cost"], 220.0)
        self.assertEqual(validate_currency_code("KES"), "KES")
        with self.assertRaises(ValueError):
            validate_currency_code("usd")

    def test_engine_accepts_a_different_configured_currency_and_rate(self):
        baseline = dict(self.engine.baseline, currency="USD", hourly_fully_loaded_cost=45.0)
        usd_engine = OpenAirGovernanceEngine(baseline)
        trace = usd_engine.evaluate_crm_event(
            self.make_event(
                currency="USD",
                financial_exposure_amount=100,
                human_review={"decision": "approved_ai_proposal"},
            )
        )

        self.assertEqual(trace["value_realisation_ledger"]["currency"], "USD")
        self.assertEqual(trace["value_realisation_ledger"]["hourly_fully_loaded_cost"], 45.0)
        summary = usd_engine.generate_executive_summary()
        self.assertEqual(summary["currency"], "USD")
        self.assertEqual(summary["hourly_fully_loaded_cost"], 45.0)

    def test_override_records_pending_or_supplied_learning_without_inventing_facts(self):
        event = self.make_event(
            door_type="one_way_door",
            human_review={"decision": "override_and_reject_ai"},
        )
        passport = self.engine.evaluate_crm_event(event)["air_agent_passport"]
        self.assertIsNone(passport["authorized_by_executive_role"])
        self.assertEqual(passport["authorization_assessment"], "not_recorded")
        self.assertEqual(passport["post_incident_learning_entry"]["status"], "pending")
        self.assertIsNone(passport["post_incident_learning_entry"]["control_adjustment"])
        self.assertEqual(passport["post_incident_learning_log"], [])

        event.update(
            authorized_by_executive_role="Chief Operating Officer",
            authorization_timestamp="2026-01-01T10:00:00Z",
            human_review={
                "decision": "override_and_reject_ai",
                "lesson_learned": "Confirm the customer request",
                "control_adjustment": "Added a review step",
            },
        )
        passport = self.engine.evaluate_crm_event(event)["air_agent_passport"]
        self.assertEqual(passport["authorization_assessment"], "provided_unverified")
        self.assertEqual(passport["authorized_by_executive_role"], "Chief Operating Officer")
        entry = passport["post_incident_learning_entry"]
        self.assertEqual(entry["status"], "reported_unverified")
        self.assertEqual(entry["incident_trace_id"], event["trace_id"])
        self.assertEqual(entry["control_adjustment"], "Added a review step")
        self.assertEqual(passport["post_incident_learning_log"], [entry])

    def test_approval_has_no_learning_entry(self):
        trace = self.engine.evaluate_crm_event(self.make_event(
            door_type="one_way_door",
            human_review={"decision": "approved_ai_proposal"},
        ))
        self.assertIsNone(trace["air_agent_passport"]["post_incident_learning_entry"])

    def test_uppercase_reject_records_pending_learning(self):
        trace = self.engine.evaluate_crm_event(self.make_event(
            door_type="one_way_door", human_review={"decision": "REJECT"},
        ))
        self.assertEqual(trace["air_agent_passport"]["post_incident_learning_entry"]["status"], "pending")
        self.assertEqual(trace["value_realisation_ledger"]["final_status"], "blocked_by_human_catch")

    def test_containment_summary_includes_pending_without_misclassifying_it(self):
        empty = self.engine.generate_executive_summary()["containment_telemetry"]
        self.assertEqual(empty["total_tasks_processed"], 0)
        self.assertIsNone(empty["completed_with_human_oversight"]["percentage"])
        self.engine.evaluate_crm_event(self.make_event(
            trace_id="autonomous", model_confidence=0.99,
            agency_score=0, impact_score=0, reach_score=0,
        ))
        self.engine.evaluate_crm_event(self.make_event(
            trace_id="approved", door_type="one_way_door",
            human_review={"decision": "approved_ai_proposal"},
        ))
        self.engine.evaluate_crm_event(self.make_event(
            trace_id="blocked", door_type="one_way_door",
            human_review={"decision": "override_and_reject_ai"},
        ))
        self.engine.evaluate_crm_event(self.make_event(
            trace_id="pending", door_type="one_way_door",
        ), pending_human_review=True)
        split = self.engine.generate_executive_summary()["containment_telemetry"]
        self.assertEqual(split["total_tasks_processed"], 4)
        for field in ("completed_without_human_intervention", "completed_with_human_oversight",
                      "intercepted_and_blocked_by_human", "pending_human_review"):
            self.assertEqual(split[field], {"count": 1, "percentage": 25.0})
        self.assertEqual(split["total_human_supervised_rate_pct"], 75.0)
        self.assertEqual(split["other_or_unknown"]["count"], 0)

    def test_pre_deployment_readiness_blocks_missing_controls(self):
        result = self.engine.evaluate_pre_deployment_readiness(
            {
                "defined_bottleneck": "Manual claim categorization",
                "target_kpi": "Reduce handling time",
                "non_ai_baseline_measured": True,
                "data_completeness_score": 0.92,
                "popia_consent_verified": True,
                "representativeness_checked": True,
                "lineage_documented": True,
                "recourse_by_design_verified": False,
                "vendor_transparency_verified": True,
                "tevv_completed": True,
                "adversarial_red_team_passed": True,
                "bias_audit_passed": True,
                "tevv_report_hash": "sha256:" + ("a" * 64),
            }
        )
        self.assertEqual(result["gate_status"], "NO_GO_REMEDIATE_FIRST")
        self.assertFalse(result["deployment_permitted"])
        self.assertIn("BUILD_HUMAN_EXPLAINABILITY_AND_APPEAL_RECOURSE", result["remediation_mandates"])
        with self.assertRaises(ValueError):
            self.engine.evaluate_pre_deployment_readiness({"data_completeness_score": 2})
        invalid_tevv = self.engine.evaluate_pre_deployment_readiness(
            {
                "defined_bottleneck": "Manual categorization",
                "target_kpi": "Reduce handling time",
                "non_ai_baseline_measured": True,
                "data_completeness_score": 0.92,
                "popia_consent_verified": True,
                "representativeness_checked": True,
                "lineage_documented": True,
                "recourse_by_design_verified": True,
                "vendor_transparency_verified": True,
                "tevv_completed": False,
                "tevv_report_hash": "not-a-hash",
            }
        )
        self.assertIn("COMPLETE_TEVV_EVALUATION", invalid_tevv["remediation_mandates"])
        self.assertIn("RECORD_VALID_TEVV_REPORT_HASH", invalid_tevv["remediation_mandates"])

    def test_multi_agent_workflow_reports_ratios_roles_events_and_pathologies(self):
        result = self.engine.evaluate_multi_agent_workflow(
            {
                "orchestration_id": "fleet-test",
                "worker_agents": 8,
                "junior_agents": 3,
                "supervisor_agents": 2,
                "manager_agents": 1,
                "total_agents": 14,
                "idle_agents": 4,
                "idle_time_seconds": 120,
                "active_agents_per_human_manager": 16,
                "total_inter_agent_messages": 100,
                "substantive_payload_messages": 70,
                "ceremonial_chatter_messages": 30,
                "permission_requests_count": 60,
                "verified_external_outcomes": 10,
                "zero_value_passthrough_hops": 2,
                "sub_agents_spawned": 25,
                "event_counts": {"thank_you": 30000, "structured_handoff": 70},
            }
        )
        self.assertEqual(result["role_counts"]["total_agents"], 14)
        self.assertEqual(result["role_counts"]["worker_agents"], 8)
        self.assertEqual(result["idle_time_seconds"], 120)
        self.assertEqual(result["event_counts"]["thank_you"], 30000)
        metrics = result["work_quality_metrics"]
        self.assertEqual(metrics["signal_to_chatter_ratio"], 0.7)
        self.assertEqual(metrics["ceremonial_chatter_rate"], 0.3)
        self.assertEqual(metrics["permission_to_output_ratio"], 6.0)
        self.assertIn("HIGH_CEREMONIAL_CHATTER_30.0%_EXCEEDS_10%", result["pathologies_detected"])
        self.assertIn("HUMAN_SPAN_OF_CONTROL_OVERLOAD_16_AGENTS", result["pathologies_detected"])
        self.assertEqual(
            result["thresholds"]["assessment"],
            "configurable_operational_parameters_not_validated_benchmarks",
        )
        with self.assertRaises(ValueError):
            self.engine.evaluate_multi_agent_workflow(
                {"total_inter_agent_messages": 2, "ceremonial_chatter_messages": 3}
            )
        with self.assertRaises(ValueError):
            self.engine.evaluate_multi_agent_workflow({"max_permission_checks_per_task": 0})
        with self.assertRaises(ValueError):
            self.engine.evaluate_multi_agent_workflow({"max_agents_per_human_manager": 0})

    def test_multi_agent_zero_outcomes_do_not_invent_a_ratio(self):
        result = self.engine.evaluate_multi_agent_workflow({})
        self.assertIsNone(result["work_quality_metrics"]["signal_to_chatter_ratio"])
        self.assertIsNone(result["work_quality_metrics"]["permission_to_output_ratio"])
        self.assertEqual(result["governance_action"], "NO_PATHOLOGY_FLAGGED")

    def test_readiness_records_data_provenance_and_shadow_ai_inventory(self):
        result = self.engine.evaluate_pre_deployment_readiness(
            {
                "defined_bottleneck": "Manual categorization",
                "target_kpi": "Reduce handling time",
                "non_ai_baseline_measured": True,
                "data_completeness_score": 0.92,
                "popia_consent_verified": True,
                "representativeness_checked": True,
                "lineage_documented": True,
                "recourse_by_design_verified": True,
                "vendor_transparency_verified": True,
                "dataset_version_id": "claims-warehouse-v2026.12",
                "source_system_uri": "https://example.test/warehouse",
                "last_cleaned_timestamp": "2026-12-20T08:00:00+02:00",
                "shadow_ai_and_vendor_inventory": {
                    "shadow_ai_and_vendor_inventory_verified": True,
                    "inventory_evidence_sha256": "a" * 64,
                    "embedded_vendor_ai_features_catalogued": 4,
                    "unapproved_shadow_tools_detected": 0,
                    "unapproved_tools_remediated_or_blocked": True,
                    "good_faith_override_protection": True,
                },
                "workforce_psychological_safety_and_role_clarity": {
                    "good_faith_override_protection": True,
                    "role_threat_mitigation_plan": True,
                },
            }
        )
        audit = result["data_readiness_audit"]
        self.assertEqual(audit["dataset_version_id"], "claims-warehouse-v2026.12")
        self.assertEqual(audit["last_cleaned_timestamp"], "2026-12-20T08:00:00+02:00")
        self.assertEqual(result["gate_status"], "GO_APPROVED_FOR_DEPLOYMENT")

        failed = self.engine.evaluate_pre_deployment_readiness(
            {
                "shadow_ai_and_vendor_inventory": {
                    "shadow_ai_and_vendor_inventory_verified": False,
                    "inventory_evidence_sha256": "",
                    "embedded_vendor_ai_features_catalogued": 0,
                    "unapproved_shadow_tools_detected": 2,
                    "unapproved_tools_remediated_or_blocked": False,
                    "good_faith_override_protection": False,
                }
            }
        )
        self.assertIn("RISK_SHADOW_AI_INVENTORY_NOT_VERIFIED", failed["remediation_mandates"])
        self.assertIn(
            "RISK_UNREMEDIATED_SHADOW_AI_TOOLS_DETECTED_2",
            failed["remediation_mandates"],
        )


if __name__ == "__main__":
    unittest.main()

