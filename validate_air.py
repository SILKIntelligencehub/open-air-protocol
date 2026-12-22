#!/usr/bin/env python3
"""Open A.I.R. Protocol v0.1 runtime governance and value-realisation demo.

Framework references do not constitute certification, legal compliance, or
validated risk measurement.
"""

import argparse
import csv
import json
import math
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from air_v04_guardrails import validate_pre_deployment_shadow_ai_gate


CURRENCY_CODE_PATTERN = re.compile(r"^[A-Z]{3}$")


def validate_currency_code(value: Any) -> str:
    if not isinstance(value, str) or not CURRENCY_CODE_PATTERN.fullmatch(value):
        raise ValueError("currency must be a three-letter uppercase ISO 4217 code")
    return value


def nonnegative_amount(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a non-negative number")
    try:
        amount = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a non-negative number") from exc
    if not math.isfinite(amount) or amount < 0:
        raise ValueError(f"{name} must be a non-negative finite number")
    return amount


def learning_entry(trace_id: str, recorded_at: str, review: Dict[str, Any]) -> Dict[str, Any]:
    lesson = review.get("lesson_learned")
    adjustment = review.get("control_adjustment")
    if (lesson is None) != (adjustment is None):
        raise ValueError("lesson_learned and control_adjustment must be supplied together")
    if lesson is not None and (
        not isinstance(lesson, str) or not lesson.strip()
        or not isinstance(adjustment, str) or not adjustment.strip()
    ):
        raise ValueError("lesson_learned and control_adjustment must be non-empty text")
    return {
        "incident_trace_id": trace_id,
        "recorded_at": recorded_at,
        "lesson_learned": lesson,
        "control_adjustment": adjustment,
        "status": "reported_unverified" if lesson is not None else "pending",
    }


def nonnegative_integer(value: Any, name: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a non-negative integer")
    try:
        amount = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a non-negative integer") from exc
    if amount < 0 or isinstance(value, float) and not value.is_integer():
        raise ValueError(f"{name} must be a non-negative integer")
    if isinstance(value, str) and str(amount) != value.strip():
        raise ValueError(f"{name} must be a non-negative integer")
    return amount


class OpenAirGovernanceEngine:
    def __init__(self, baseline: Dict[str, Any]):
        self.baseline = baseline
        self.baseline["currency"] = validate_currency_code(baseline.get("currency", "ZAR"))
        self.baseline["hourly_fully_loaded_cost"] = nonnegative_amount(
            baseline.get("hourly_fully_loaded_cost", 220.0), "hourly_fully_loaded_cost"
        )
        self.baseline["max_autonomous_amount"] = nonnegative_amount(
            baseline.get("max_autonomous_amount", 500.0), "max_autonomous_amount"
        )
        self.trace_logs: List[Dict[str, Any]] = []
        self.uog_runtime_state: Dict[str, Dict[str, Any]] = {}
        self.metrics = {
            "total_transactions": 0,
            "autonomous_two_way_doors": 0,
            "escalated_one_way_doors": 0,
            "kill_switch_blocks": 0,
            "unauthorized_tool_blocks": 0,
            "model_drift_alerts": 0,
            "human_overrides_caught": 0,
            "rubber_stamp_flags": 0,
            "cognitive_fatigue_alerts": 0,
            "continuous_reassessment_downgrades": 0,
            "pcr_minutes_saved": 0.0,
            "value_leakage_prevented": 0.0,
            "rework_ai_debt_minutes": 0.0,
        }

    @classmethod
    def from_silk_csv(cls, csv_path: str) -> "OpenAirGovernanceEngine":
        """
        Parses SILK A.I.R.™ Enterprise Debt / Human Readiness CSV exports.
        Falls back to the calibrated South African BPO baseline if file is absent.
        """
        baseline = {
            "org_id": "Test AI",
            "industry": "BPO",
            "geography": "South Africa",
            "human_readiness_index": 0.619,
            "ai_enterprise_debt_score": 0.732,
            "debt_classification": "Severe Enterprise Debt",
            "decision_debt": 0.700,
            "governance_debt": 0.688,
            "architecture_debt": 0.688,
            "transformation_debt": 0.778,
            "agentic_ai_debt": 0.583,
            "value_realisation_debt": 0.844,
            "currency": "ZAR",
            "hourly_fully_loaded_cost": 220.0,
            "max_autonomous_amount": 500.0,
        }

        config_path = Path(__file__).with_name("air-config.json")
        if config_path.exists():
            with config_path.open(encoding="utf-8-sig") as config_file:
                config = json.load(config_file)
            value_realisation = config.get("value_realisation", {})
            governance_parameters = config.get("governance_parameters", {})
            baseline["currency"] = validate_currency_code(
                value_realisation.get("currency", baseline["currency"])
            )
            baseline["hourly_fully_loaded_cost"] = nonnegative_amount(
                value_realisation.get(
                    "hourly_fully_loaded_cost", baseline["hourly_fully_loaded_cost"]
                ),
                "hourly_fully_loaded_cost",
            )
            baseline["max_autonomous_amount"] = nonnegative_amount(
                governance_parameters.get(
                    "max_autonomous_amount", baseline["max_autonomous_amount"]
                ),
                "max_autonomous_amount",
            )

        if os.path.exists(csv_path):
            with open(csv_path, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("Decision Debt™"):
                        baseline["org_id"] = row.get("Organisation", baseline["org_id"])
                        baseline["industry"] = row.get("Industry", baseline["industry"])
                        baseline["geography"] = row.get("Geography", baseline["geography"])
                        baseline["decision_debt"] = float(row["Decision Debt™"])
                        baseline["governance_debt"] = float(row["Governance Debt™"])
                        baseline["architecture_debt"] = float(
                            row.get("Architecture Debt™") or baseline["architecture_debt"]
                        )
                        baseline["transformation_debt"] = float(
                            row.get("Transformation Debt™") or baseline["transformation_debt"]
                        )
                        baseline["agentic_ai_debt"] = float(row.get("Agentic AI Debt™", baseline["agentic_ai_debt"]))
                        baseline["value_realisation_debt"] = float(row["Value Realisation Debt™"])
                        baseline["ai_enterprise_debt_score"] = float(row["AI Enterprise Debt Score™ (AEDS™)"])
                        baseline["debt_classification"] = row.get("Debt Classification™", baseline["debt_classification"])
                        break
        return cls(baseline)

    def compute_air_risk_score(self, agency: float, impact: float, reach: float) -> Dict[str, Any]:
        """
        Agentic Risk-Tiering: Combines Agency, Impact, and Reach, weighted by
        SILK's Agentic AI Debt™ and Governance Debt™.
        """
        raw_air_risk = (agency + impact + reach) / 3.0
        debt_multiplier = (
            1.0
            + (0.20 * self.baseline["agentic_ai_debt"])
            + (0.10 * self.baseline["governance_debt"])
            + (0.05 * self.baseline.get("architecture_debt", 0.0))
            + (0.05 * self.baseline.get("transformation_debt", 0.0))
        )
        composite_score = round(min(1.0, raw_air_risk * debt_multiplier), 3)

        if composite_score >= 0.70:
            tier = "TIER_3_HIGH_RISK_AGENTIC"
        elif composite_score >= 0.40:
            tier = "TIER_2_MODERATE_RISK_SUPERVISED"
        else:
            tier = "TIER_1_LOW_RISK_AUTONOMOUS"

        return {
            "agency": agency,
            "impact": impact,
            "reach": reach,
            "debt_adjusted_air_risk_score": composite_score,
            "air_risk_tier": tier,
        }

    def calculate_dynamic_confidence_threshold(self, base_threshold: float = 0.80) -> float:
        """
        Risk-adjusted confidence gate: high Decision Debt™ and Governance Debt™
        automatically tighten the autonomy bar before AI can execute unassisted.
        """
        adjusted = (
            base_threshold
            + (0.15 * self.baseline["decision_debt"])
            + (0.10 * self.baseline["governance_debt"])
        )
        return round(min(0.99, adjusted), 3)

    def evaluate_pre_deployment_readiness(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate Stage 0 readiness declarations before live deployment."""
        remediation_mandates = []
        bottleneck = proposal.get("defined_bottleneck")
        target_kpi = proposal.get("target_kpi")
        if not isinstance(bottleneck, str) or not bottleneck.strip():
            remediation_mandates.append("DEFINE_MEASURABLE_BUSINESS_BOTTLENECK")
        if proposal.get("non_ai_baseline_measured") is not True:
            remediation_mandates.append("MEASURE_NON_AI_BASELINE_BEFORE_AUTOMATION")
        if not isinstance(target_kpi, str) or not target_kpi.strip():
            remediation_mandates.append("DEFINE_TARGET_KPI")

        data_score = nonnegative_amount(
            proposal.get("data_completeness_score", 0.0), "data_completeness_score"
        )
        if data_score > 1:
            raise ValueError("data_completeness_score must be between 0 and 1")
        min_data_score = nonnegative_amount(
            proposal.get("min_required_data_score", 0.80), "min_required_data_score"
        )
        if min_data_score > 1:
            raise ValueError("min_required_data_score must be between 0 and 1")
        if data_score < min_data_score:
            remediation_mandates.append(
                f"DATA_HYGIENE_BELOW_THRESHOLD_{data_score:.2f}<{min_data_score:.2f}"
            )
        readiness_checks = (
            ("popia_consent_verified", "VERIFY_POPIA_CONSENT_AND_PURPOSE_LIMITATION"),
            ("representativeness_checked", "AUDIT_DATASET_REPRESENTATIVENESS"),
            ("lineage_documented", "DOCUMENT_DATA_LINEAGE"),
            ("recourse_by_design_verified", "BUILD_HUMAN_EXPLAINABILITY_AND_APPEAL_RECOURSE"),
            ("vendor_transparency_verified", "COMPLETE_VENDOR_FALLBACK_AND_DATA_AUDIT"),
        )
        for field, mandate in readiness_checks:
            if proposal.get(field) is not True:
                remediation_mandates.append(mandate)
        tevv_fields = (
            ("tevv_completed", "COMPLETE_TEVV_EVALUATION"),
            ("adversarial_red_team_passed", "COMPLETE_ADVERSARIAL_RED_TEAM_TEST"),
            ("bias_audit_passed", "COMPLETE_BIAS_AUDIT"),
        )
        tevv_declared = any(field in proposal for field, _ in tevv_fields) or "tevv_report_hash" in proposal
        for field, mandate in tevv_fields:
            if tevv_declared and proposal.get(field) is not True:
                remediation_mandates.append(mandate)
        if tevv_declared:
            report_hash = proposal.get("tevv_report_hash")
            if not isinstance(report_hash, str) or not re.fullmatch(r"sha256:[a-f0-9]{64}", report_hash):
                remediation_mandates.append("RECORD_VALID_TEVV_REPORT_HASH")
        dataset_id = proposal.get("dataset_version_id")
        cleaned_at = proposal.get("last_cleaned_timestamp")
        source_uri = proposal.get("source_system_uri")
        if "dataset_version_id" in proposal and (
            not isinstance(dataset_id, str) or not dataset_id.strip()
        ):
            remediation_mandates.append("RECORD_DATASET_VERSION_ID")
        if "last_cleaned_timestamp" in proposal:
            if not isinstance(cleaned_at, str):
                remediation_mandates.append("RECORD_LAST_CLEANED_TIMESTAMP")
            else:
                try:
                    parsed = datetime.fromisoformat(cleaned_at.replace("Z", "+00:00"))
                    if parsed.tzinfo is None:
                        remediation_mandates.append("RECORD_TIMEZONE_AWARE_LAST_CLEANED_TIMESTAMP")
                except ValueError:
                    remediation_mandates.append("RECORD_VALID_LAST_CLEANED_TIMESTAMP")
        if source_uri is not None and (
            not isinstance(source_uri, str) or not source_uri.startswith("https://")
        ):
            remediation_mandates.append("RECORD_HTTPS_SOURCE_SYSTEM_URI")

        inventory = proposal.get("shadow_ai_and_vendor_inventory")
        if inventory is not None:
            _, shadow_flags = validate_pre_deployment_shadow_ai_gate(proposal)
            remediation_mandates.extend(shadow_flags)
        workforce = proposal.get("workforce_psychological_safety_and_role_clarity")
        if workforce is not None:
            if not isinstance(workforce, dict):
                raise ValueError("workforce_psychological_safety_and_role_clarity must be an object")
            if workforce.get("good_faith_override_protection") is not True:
                remediation_mandates.append("RISK_MISSING_GOOD_FAITH_OVERRIDE_PROTECTION")
            if workforce.get("role_threat_mitigation_plan") is not True:
                remediation_mandates.append("RISK_MISSING_ROLE_THREAT_MITIGATION_PLAN")

        if remediation_mandates:
            gate_status = "NO_GO_REMEDIATE_FIRST"
        elif self.baseline.get("data_readiness_debt", 0.0) > 0.65:
            gate_status = "CONDITIONAL_SANDBOX_ONLY"
        else:
            gate_status = "GO_APPROVED_FOR_DEPLOYMENT"
        return {
            "gate_status": gate_status,
            "deployment_permitted": gate_status == "GO_APPROVED_FOR_DEPLOYMENT",
            "data_completeness_score": data_score,
            "remediation_mandates": remediation_mandates,
            "business_problem_fit": {
                "defined_bottleneck": bottleneck,
                "non_ai_baseline_measured": proposal.get("non_ai_baseline_measured") is True,
                "target_kpi": target_kpi,
            },
            "data_readiness_audit": {
                "data_completeness_score": data_score,
                "popia_consent_verified": proposal.get("popia_consent_verified") is True,
                "representativeness_checked": proposal.get("representativeness_checked") is True,
                "lineage_documented": proposal.get("lineage_documented") is True,
                "dataset_version_id": dataset_id,
                "source_system_uri": source_uri,
                "last_cleaned_timestamp": cleaned_at,
            },
            "model_evaluation_and_red_team": {
                "tevv_completed": proposal.get("tevv_completed") is True,
                "adversarial_red_team_passed": proposal.get("adversarial_red_team_passed") is True,
                "bias_audit_passed": proposal.get("bias_audit_passed") is True,
                "independent_qa_lab_id": proposal.get("independent_qa_lab_id"),
                "known_generalizability_limits": proposal.get("known_generalizability_limits", []),
                "tevv_report_hash": proposal.get("tevv_report_hash"),
                "assessment": "declared_unverified" if tevv_declared else "not_recorded",
            },
            "recourse_by_design_verified": proposal.get("recourse_by_design_verified") is True,
            "vendor_transparency_verified": proposal.get("vendor_transparency_verified") is True,
            "shadow_ai_and_vendor_inventory": inventory if inventory is not None else None,
            "workforce_psychological_safety_and_role_clarity": workforce if workforce is not None else None,
            "assessment": "declarations_not_independently_verified",
        }

    def evaluate_multi_agent_workflow(self, fleet_run: Dict[str, Any]) -> Dict[str, Any]:
        """Assess multi-agent work quality without treating counts as verified outcomes."""
        integer_fields = (
            "total_inter_agent_messages", "substantive_payload_messages",
            "ceremonial_chatter_messages", "permission_requests_count",
            "verified_external_outcomes", "sub_agents_spawned",
            "zero_value_passthrough_hops", "active_agents_per_human_manager",
            "max_permission_checks_per_task", "max_agents_per_human_manager",
            "idle_agents", "idle_time_seconds", "worker_agents",
            "junior_agents", "supervisor_agents", "manager_agents",
        )
        values = {
            field: nonnegative_integer(fleet_run.get(field, 0), field)
            for field in integer_fields
        }
        values["verified_external_outcomes"] = nonnegative_integer(
            fleet_run.get("verified_external_outcomes", 0), "verified_external_outcomes"
        )
        total_messages = values["total_inter_agent_messages"]
        substantive_messages = values["substantive_payload_messages"]
        ceremonial_messages = values["ceremonial_chatter_messages"]
        if substantive_messages + ceremonial_messages > total_messages:
            raise ValueError("substantive and ceremonial messages cannot exceed total messages")
        max_chatter = nonnegative_amount(
            fleet_run.get("max_ceremonial_chatter_ratio", 0.10),
            "max_ceremonial_chatter_ratio",
        )
        if max_chatter > 1:
            raise ValueError("max_ceremonial_chatter_ratio must be between 0 and 1")

        permission_limit = values["max_permission_checks_per_task"]
        if "max_permission_checks_per_task" not in fleet_run:
            permission_limit = 5
        elif permission_limit < 1:
            raise ValueError("max_permission_checks_per_task must be at least 1")
        span_limit = values["max_agents_per_human_manager"]
        if "max_agents_per_human_manager" not in fleet_run:
            span_limit = 15
        elif span_limit < 1:
            raise ValueError("max_agents_per_human_manager must be at least 1")
        outcomes = values["verified_external_outcomes"]
        signal_ratio = substantive_messages / total_messages if total_messages else None
        chatter_rate = ceremonial_messages / total_messages if total_messages else None
        permission_ratio = values["permission_requests_count"] / outcomes if outcomes else None

        pathologies = []
        if chatter_rate is not None and chatter_rate > max_chatter:
            pathologies.append(
                f"HIGH_CEREMONIAL_CHATTER_{chatter_rate * 100:.1f}%_EXCEEDS_{max_chatter * 100:.0f}%"
            )
        if permission_ratio is not None and permission_ratio > permission_limit:
            pathologies.append(
                f"PERMISSION_LOOP_DETECTED_{permission_ratio:.2f}_CHECKS_PER_OUTCOME"
            )
        if values["zero_value_passthrough_hops"]:
            pathologies.append(
                f"ZERO_VALUE_PASSTHROUGH_SUPERVISORS_{values['zero_value_passthrough_hops']}_HOPS"
            )
        if values["sub_agents_spawned"] > outcomes * 2:
            pathologies.append(
                f"BOT_BLOAT_SUB_AGENT_SPAWNING_{values['sub_agents_spawned']}_SUB_AGENTS"
            )
        if values["active_agents_per_human_manager"] > span_limit:
            pathologies.append(
                f"HUMAN_SPAN_OF_CONTROL_OVERLOAD_{values['active_agents_per_human_manager']}_AGENTS"
            )

        event_counts = fleet_run.get("event_counts", {})
        if not isinstance(event_counts, dict):
            raise ValueError("event_counts must be an object")
        safe_event_counts = {
            str(event): nonnegative_integer(count, f"event_counts.{event}")
            for event, count in event_counts.items()
            if isinstance(event, str) and event.strip()
        }
        role_counts = {
            "worker_agents": values["worker_agents"],
            "junior_agents": values["junior_agents"],
            "supervisor_agents": values["supervisor_agents"],
            "manager_agents": values["manager_agents"],
        }
        supplied_total = fleet_run.get("total_agents")
        role_counts["total_agents"] = (
            nonnegative_integer(supplied_total, "total_agents")
            if supplied_total is not None
            else sum(role_counts.values())
        )
        return {
            "orchestration_id": fleet_run.get("orchestration_id", "fleet-run-001"),
            "human_manager_role": fleet_run.get("human_manager_role"),
            "role_counts": role_counts,
            "idle_agents": values["idle_agents"],
            "idle_time_seconds": values["idle_time_seconds"],
            "event_counts": safe_event_counts,
            "active_agents_per_human_manager": values["active_agents_per_human_manager"],
            "work_quality_metrics": {
                "signal_to_chatter_ratio": round(signal_ratio, 3) if signal_ratio is not None else None,
                "ceremonial_chatter_rate": round(chatter_rate, 3) if chatter_rate is not None else None,
                "permission_to_output_ratio": round(permission_ratio, 2) if permission_ratio is not None else None,
                "zero_value_passthrough_hops": values["zero_value_passthrough_hops"],
                "sub_agents_spawned": values["sub_agents_spawned"],
                "verified_external_outcomes": outcomes,
            },
            "thresholds": {
                "max_ceremonial_chatter_ratio": max_chatter,
                "max_permission_checks_per_task": permission_limit,
                "max_agents_per_human_manager": span_limit,
                "assessment": "configurable_operational_parameters_not_validated_benchmarks",
            },
            "governance_action": "THROTTLE_AND_PRUNE_BOT_BLOAT" if pathologies else "NO_PATHOLOGY_FLAGGED",
            "pathologies_detected": pathologies,
            "assessment": "recorded_inputs_not_independently_verified",
        }

    def evaluate_crm_event(self, event: Dict[str, Any], pending_human_review: bool = False) -> Dict[str, Any]:
        """
        Evaluates a single CRM/CCaaS task through Unit of Governance Boundaries,
        Decision Science, Regulatory, Neuroscience, and Behavioral Science checks.
        """
        self.metrics["total_transactions"] += 1
        uog_id = event.get("uog_id", "uog-default-01")
        state = self.uog_runtime_state.setdefault(
            uog_id, {"total": 0, "overrides": 0, "downgraded": False}
        )
        state["total"] += 1

        required_confidence = self.calculate_dynamic_confidence_threshold(
            event.get("base_confidence_threshold", 0.80)
        )

        # Agentic risk score includes the current SILK legacy/silo debt baselines.
        air_risk = self.compute_air_risk_score(
            agency=float(event.get("agency_score", 0.5)),
            impact=float(event.get("impact_score", 0.5)),
            reach=float(event.get("reach_score", 0.3)),
        )

        door_type = event["door_type"]
        expected_hash = event.get("expected_model_version_hash")
        observed_hash = event.get("observed_model_version_hash")
        model_drift_detected = None
        if expected_hash is not None and observed_hash is not None:
            model_drift_detected = expected_hash != observed_hash
            if model_drift_detected:
                self.metrics["model_drift_alerts"] += 1
        model_version_assessment = (
            "not_configured"
            if expected_hash is None and observed_hash is None
            else "comparison_incomplete"
            if model_drift_detected is None
            else "drift_detected"
            if model_drift_detected
            else "versions_match"
        )
        currency = validate_currency_code(event.get("currency", self.baseline["currency"]))
        if currency != self.baseline["currency"]:
            raise ValueError("event currency must match the configured baseline currency")
        exposure_amount = nonnegative_amount(
            event.get("financial_exposure_amount", 0.0), "financial_exposure_amount"
        )
        max_autonomous_amount = nonnegative_amount(
            event.get("max_autonomous_amount", self.baseline["max_autonomous_amount"]),
            "max_autonomous_amount",
        )
        ai_confidence = float(event["model_confidence"])
        material_legal_impact = bool(event.get("material_legal_or_personal_impact", False))

        # Unit of Governance Boundary & Kill-Switch Checks
        kill_switch_state = event.get("kill_switch_state", "active")
        requested_tool = event.get("requested_tool", "crm_read_only")
        permitted_tools = event.get("permitted_tools", ["crm_read_only", "faq_responder"])
        sub_delegation_attempted = bool(event.get("sub_agent_delegation_attempted", False))
        sub_delegation_allowed = bool(event.get("sub_agent_delegation_allowed", False))

        escalation_reasons = []
        if pending_human_review:
            escalation_reasons.append("LIVE_DEMO_REQUIRES_HUMAN_REVIEW")
        if kill_switch_state != "active":
            self.metrics["kill_switch_blocks"] += 1
            escalation_reasons.append(f"AIR_KILL_SWITCH_{kill_switch_state.upper()}")
        if requested_tool not in permitted_tools:
            self.metrics["unauthorized_tool_blocks"] += 1
            escalation_reasons.append(f"AIR_UNAUTHORIZED_TOOL_{requested_tool}")
        if model_drift_detected:
            escalation_reasons.append("THIRD_PARTY_MODEL_VERSION_DRIFT")
        elif model_version_assessment == "comparison_incomplete":
            escalation_reasons.append("THIRD_PARTY_MODEL_VERSION_COMPARISON_INCOMPLETE")
        if sub_delegation_attempted and not sub_delegation_allowed:
            escalation_reasons.append("AIR_SUB_AGENT_DELEGATION_PROHIBITED")
        if state["downgraded"]:
            escalation_reasons.append("AIR_CONTINUOUS_REASSESSMENT_AUTONOMY_DOWNGRADED")
        if air_risk["air_risk_tier"] == "TIER_3_HIGH_RISK_AGENTIC":
            escalation_reasons.append(f"AIR_HIGH_RISK_TIER_{air_risk['debt_adjusted_air_risk_score']}")
        if door_type == "one_way_door":
            escalation_reasons.append("BEZOS_ONE_WAY_DOOR_IRREVERSIBLE")
        if exposure_amount > max_autonomous_amount:
            escalation_reasons.append(
                f"FINANCIAL_LIMIT_EXCEEDED_{currency}{exposure_amount:.2f}>"
                f"{currency}{max_autonomous_amount:.2f}"
            )
        if material_legal_impact:
            escalation_reasons.append("POPIA_SEC71_AND_EU_AI_ACT_ART14_MANDATORY_OVERSIGHT")
        if ai_confidence < required_confidence:
            escalation_reasons.append(f"CONFIDENCE_{ai_confidence}_BELOW_DEBT_ADJUSTED_GATE_{required_confidence}")

        requires_human = len(escalation_reasons) > 0
        execution_chain = [
            {
                "step": 1,
                "daci_role": "driver",
                "actor_type": "ai_agent",
                "actor_id": event["agent_id"],
                "proposed_action": event["proposed_action"],
                "requested_tool": requested_tool,
                "model_confidence": ai_confidence,
                "required_confidence_gate": required_confidence,
                "gate_status": "ESCALATED_TO_APPROVER" if requires_human else "AUTONOMOUS_GREEN_LIGHT",
                "escalation_reasons": escalation_reasons,
            }
        ]

        baseline_minutes = float(event.get("baseline_manual_minutes", 5.0))
        pcr_saved = 0.0
        leakage_prevented = 0.0
        rework_minutes = 0.0
        incident_learning = None

        if not requires_human:
            self.metrics["autonomous_two_way_doors"] += 1
            pcr_saved = baseline_minutes
            self.metrics["pcr_minutes_saved"] += pcr_saved
            final_status = "executed_autonomously"
        elif pending_human_review:
            self.metrics["escalated_one_way_doors"] += 1
            final_status = "pending_human_review"
        else:
            self.metrics["escalated_one_way_doors"] += 1
            human_review = event.get("human_review", {})
            review_sec = int(human_review.get("review_duration_seconds", 20))
            min_sec = int(event.get("min_human_review_seconds", 12))
            streak = int(human_review.get("consecutive_review_streak", 1))
            max_streak = int(event.get("max_consecutive_reviews", 15))

            # Neuroscience Guardrails
            rubber_stamp = review_sec < min_sec
            fatigue_alert = streak > max_streak
            if rubber_stamp:
                self.metrics["rubber_stamp_flags"] += 1
                if not state["downgraded"]:
                    state["downgraded"] = True
                    self.metrics["continuous_reassessment_downgrades"] += 1
            if fatigue_alert:
                self.metrics["cognitive_fatigue_alerts"] += 1

            # Behavioral Science Telemetry
            human_decision = human_review.get("decision", "approved_ai_proposal")
            human_catch = human_decision in ("override_and_reject_ai", "REJECT")
            if human_catch:
                incident_learning = learning_entry(
                    event["trace_id"], datetime.now(timezone.utc).isoformat(), human_review
                )
                state["overrides"] += 1
                self.metrics["human_overrides_caught"] += 1
                leakage_prevented = exposure_amount
                rework_minutes = float(human_review.get("rework_minutes", 2.0))
                self.metrics["value_leakage_prevented"] += leakage_prevented
                self.metrics["rework_ai_debt_minutes"] += rework_minutes
                final_status = "blocked_by_human_catch"
            else:
                pcr_saved = round(baseline_minutes * 0.60, 2)
                self.metrics["pcr_minutes_saved"] += pcr_saved
                final_status = "approved_with_human_oversight"

            execution_chain.append(
                {
                    "step": 2,
                    "daci_role": "approver",
                    "actor_type": "human",
                    "actor_id": human_review.get("approver_id", "ops_team_lead"),
                    "neuroscience_telemetry": {
                        "review_duration_seconds": review_sec,
                        "min_required_seconds": min_sec,
                        "consecutive_review_streak": streak,
                        "rubber_stamp_detected": rubber_stamp,
                        "vigilance_decrement_alert": fatigue_alert,
                    },
                    "behavioral_telemetry": {
                        "decision": human_decision,
                        "rationale_tag": human_review.get("rationale_tag", "verified_policy_compliance"),
                        "positive_catch_kpi_credited": human_catch,
                    },
                }
            )
            friction_log = human_review.get("workaround_friction_log")
            if friction_log is not None:
                execution_chain[-1]["behavioral_telemetry"]["workaround_friction_log"] = friction_log

        friction_log = event.get("workaround_friction_log")
        if friction_log is not None:
            execution_chain[0]["behavioral_telemetry"] = {
                "workaround_friction_log": friction_log,
                "source": "unverified_event_input",
            }

        # Living Governance Record ("Agent Passport")
        model_governance = {
            "drift_assessment": model_version_assessment,
            "model_drift_detected": model_drift_detected,
        }
        for field in (
            "third_party_vendor",
            "model_name",
            "expected_model_version_hash",
            "observed_model_version_hash",
        ):
            if field in event:
                model_governance[field] = event[field]

        governance_context = {}
        redress_fields = (
            "appeal_redress_available",
            "customer_notification_required",
            "redress_channel_uri",
        )
        redress = {field: event.get(field) for field in redress_fields}
        redress["assessment"] = (
            "provided_unverified"
            if any(field in event for field in redress_fields)
            else "not_provided"
        )
        governance_context["customer_redress_and_appeal"] = redress

        linguistic_context = event.get("linguistic_context")
        record_organization_context = {
            "org_id": self.baseline["org_id"],
            "industry": self.baseline["industry"],
            "geography": self.baseline["geography"],
        }
        if linguistic_context is not None:
            record_organization_context["linguistic_and_population_context"] = linguistic_context

        trace_record = {
            "@context": {
                "@vocab": "https://open-air-protocol.org",
                
                "popia": "https://popia.co.za",
                "eu_ai_act": "https://artificialintelligenceact.eu",
            },
            "@type": "AirLivingGovernanceRecord",
            "protocol_version": "0.1.0",
            "trace_id": event["trace_id"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "air_agent_passport": {
                "uog_id": uog_id,
                "agent_id": event["agent_id"],
                "third_party_model_governance": model_governance,
                "accountable_owner_role": event.get("accountable_owner_role", "unassigned"),
                "authorized_by_executive_role": event.get("authorized_by_executive_role"),
                "authorization_timestamp": event.get("authorization_timestamp"),
                "authorization_assessment": "provided_unverified" if event.get("authorized_by_executive_role") else "not_recorded",
                "post_incident_learning_log": (
                    [incident_learning] if incident_learning and incident_learning["status"] == "reported_unverified" else []
                ),
                "post_incident_learning_entry": incident_learning,
                "kill_switch_state": kill_switch_state,
                "continuous_reassessment_downgraded": state["downgraded"],
                "air_risk_assessment": air_risk,
            },
            "organization_context": record_organization_context,
            "silk_diagnostic_baseline": {
                "human_readiness_index": self.baseline["human_readiness_index"],
                "ai_enterprise_debt_score": self.baseline["ai_enterprise_debt_score"],
                "debt_classification": self.baseline["debt_classification"],
                "decision_debt": self.baseline["decision_debt"],
                "governance_debt": self.baseline["governance_debt"],
                "architecture_debt": self.baseline.get("architecture_debt", 0.0),
                "transformation_debt": self.baseline.get("transformation_debt", 0.0),
                "data_readiness_debt": self.baseline.get("data_readiness_debt", 0.0),
                "agentic_ai_debt": self.baseline.get("agentic_ai_debt", 0.0),
                "value_realisation_debt": self.baseline.get("value_realisation_debt", 0.0),
            },
            "regulatory_compliance": {"assessment": "not_assessed"},
            "execution_chain": execution_chain,
            "value_realisation_ledger": {
                "currency": currency,
                "hourly_fully_loaded_cost": self.baseline["hourly_fully_loaded_cost"],
                "pcr_opportunity_minutes_saved": pcr_saved,
                "financial_exposure_amount": exposure_amount,
                "value_leakage_prevented": leakage_prevented,
                "rework_ai_debt_minutes": rework_minutes,
                "final_status": final_status,
            },
        }
        if governance_context:
            trace_record["governance_context"] = governance_context
        if pending_human_review:
            # Evaluation alone does not establish regulatory compliance or execution.
            trace_record["regulatory_compliance"] = {
                "assessment": "not_assessed",
            }
        self.trace_logs.append(trace_record)
        return trace_record

    def generate_executive_summary(
        self, hourly_fully_loaded_cost: Optional[float] = None
    ) -> Dict[str, Any]:
        hourly_cost = nonnegative_amount(
            self.baseline["hourly_fully_loaded_cost"]
            if hourly_fully_loaded_cost is None
            else hourly_fully_loaded_cost,
            "hourly_fully_loaded_cost",
        )
        escalated = max(1, self.metrics["escalated_one_way_doors"])
        rubber_stamp_rate = self.metrics["rubber_stamp_flags"] / escalated
        oversight_integrity = round(
            self.baseline["human_readiness_index"] * (1.0 - rubber_stamp_rate), 3
        )

        pcr_value = (self.metrics["pcr_minutes_saved"] / 60.0) * hourly_cost
        rework_cost = (self.metrics["rework_ai_debt_minutes"] / 60.0) * hourly_cost
        net_ai_value = round(
            pcr_value + self.metrics["value_leakage_prevented"] - rework_cost, 2
        )

        outcomes = {
            "executed_autonomously": 0,
            "approved_with_human_oversight": 0,
            "blocked_by_human_catch": 0,
            "pending_human_review": 0,
        }
        other = 0
        for trace in self.trace_logs:
            status = trace["value_realisation_ledger"]["final_status"]
            if status in outcomes:
                outcomes[status] += 1
            else:
                other += 1
        total = len(self.trace_logs)

        def outcome_metric(count: int) -> Dict[str, Any]:
            return {"count": count, "percentage": round(count / total * 100, 1) if total else None}

        supervised = (
            outcomes["approved_with_human_oversight"]
            + outcomes["blocked_by_human_catch"]
            + outcomes["pending_human_review"]
        )
        containment_telemetry = {
            "total_tasks_processed": total,
            "completed_without_human_intervention": outcome_metric(outcomes["executed_autonomously"]),
            "completed_with_human_oversight": outcome_metric(outcomes["approved_with_human_oversight"]),
            "intercepted_and_blocked_by_human": outcome_metric(outcomes["blocked_by_human_catch"]),
            "pending_human_review": outcome_metric(outcomes["pending_human_review"]),
            "other_or_unknown": outcome_metric(other),
            "total_human_supervised_rate_pct": round(supervised / total * 100, 1) if total else None,
            "assessment": "recorded_outcomes_not_independently_verified",
        }

        return {
            "protocol_version": "0.1.0",
            "organisation": self.baseline["org_id"],
            "currency": self.baseline["currency"],
            "hourly_fully_loaded_cost": hourly_cost,
            "debt_classification": self.baseline["debt_classification"],
            "dynamic_confidence_gate": self.calculate_dynamic_confidence_threshold(),
            "transactions_processed": self.metrics["total_transactions"],
            "autonomous_two_way_doors": self.metrics["autonomous_two_way_doors"],
            "governed_one_way_doors": self.metrics["escalated_one_way_doors"],
            "model_drift_alerts": self.metrics["model_drift_alerts"],
            "air_reassessment_downgrades": self.metrics["continuous_reassessment_downgrades"],
            "human_catches_credited": self.metrics["human_overrides_caught"],
            "containment_telemetry": containment_telemetry,
            "oversight_integrity_score": oversight_integrity,
            "pcr_opportunity_minutes_saved": round(self.metrics["pcr_minutes_saved"], 2),
            "value_leakage_prevented": round(self.metrics["value_leakage_prevented"], 2),
            "net_ai_value_realised": net_ai_value,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(__file__).with_name("air-trace-sample-output.jsonld")),
        help="Output file for the synthetic Zendesk sample (separate from live CRM traces).",
    )
    args = parser.parse_args()
    engine = OpenAirGovernanceEngine.from_silk_csv(
        str(Path(__file__).with_name("SILK_Enterprise_Debt_Export.csv"))
    )
    trace = engine.evaluate_crm_event(
        {
            "trace_id": "zendesk-synthetic-001",
            "uog_id": "uog-zendesk-test",
            "agent_id": "zendesk-demo",
            "proposed_action": "categorize_test_ticket",
            "requested_tool": "crm_read_only",
            "door_type": "one_way_door",
            "model_confidence": 0.89,
        },
        pending_human_review=True,
    )
    trace["pre_deployment_readiness_gate"] = engine.evaluate_pre_deployment_readiness(
        {
            "defined_bottleneck": "Categorize synthetic support tickets before routing",
            "target_kpi": "Reduce manual categorization without autonomous customer action",
            "non_ai_baseline_measured": True,
            "data_completeness_score": 0.92,
            "popia_consent_verified": True,
            "representativeness_checked": True,
            "lineage_documented": True,
            "recourse_by_design_verified": True,
            "vendor_transparency_verified": True,
            "dataset_version_id": "synthetic-claims-demo-v2026.12",
            "source_system_uri": "https://example.test/synthetic-data",
            "last_cleaned_timestamp": "2026-12-20T08:00:00+02:00",
            "tevv_completed": True,
            "adversarial_red_team_passed": True,
            "bias_audit_passed": True,
            "tevv_report_hash": "sha256:" + ("1" * 64),
            "shadow_ai_and_vendor_inventory": {
                "shadow_ai_and_vendor_inventory_verified": True,
                "inventory_evidence_sha256": "2" * 64,
                "embedded_vendor_ai_features_catalogued": 3,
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
    trace["multi_agent_orchestration"] = engine.evaluate_multi_agent_workflow(
        {
            "orchestration_id": "fleet-synthetic-001",
            "human_manager_role": "AI_Operations_Lead",
            "worker_agents": 8,
            "junior_agents": 3,
            "supervisor_agents": 2,
            "manager_agents": 1,
            "total_agents": 14,
            "idle_agents": 4,
            "idle_time_seconds": 420,
            "active_agents_per_human_manager": 14,
            "total_inter_agent_messages": 120,
            "substantive_payload_messages": 98,
            "ceremonial_chatter_messages": 18,
            "permission_requests_count": 42,
            "verified_external_outcomes": 10,
            "zero_value_passthrough_hops": 1,
            "sub_agents_spawned": 3,
            "event_counts": {
                "structured_handoff": 54,
                "permission_check": 42,
                "ceremonial_acknowledgement": 18,
                "human_review_escalation": 6,
            },
        }
    )
    summary = engine.generate_executive_summary()
    print("\n=== S.I.L.K OPEN A.I.R.™ v0.1 ZENDESK SAMPLE ===")
    print(json.dumps(summary, indent=2))

    with open(args.output, "w", encoding="utf-8") as out_file:
        json.dump(engine.trace_logs, out_file, indent=2)
    print(f"\nSaved synthetic Zendesk sample (JSON-LD) to: {args.output}")

