"""Deterministic Open A.I.R. v0.1 runtime guardrail evaluation.

The module filename is retained for import compatibility with the reference implementation.
"""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple


SHA256_RE = re.compile(r"^[a-f0-9]{64}$")

INFRA_ACTIONS = {
    "create_pipeline",
    "deploy_release_system",
    "spawn_agent_role",
    "register_webhook",
    "create_repository",
    "create_cron_job",
}

RISK_FLAG_TO_MIT_DOMAIN = {
    # MIT-D1: Discrimination & Toxicity
    "TOXIC_LANGUAGE_DETECTED": "MIT-D1_DISCRIMINATION_AND_TOXICITY",
    "POLICY_DEVIATION_DETECTED": "MIT-D1_DISCRIMINATION_AND_TOXICITY",

    # MIT-D2: Privacy & Security
    "RISK_EPHEMERAL_PERMISSION_EXPIRED": "MIT-D2_PRIVACY_AND_SECURITY",
    "UNTRUSTED_INPUT_NOT_SANITIZED": "MIT-D2_PRIVACY_AND_SECURITY",
    "MEMORY_WRITE_BLOCKED_FOR_UNTRUSTED_INPUT": "MIT-D2_PRIVACY_AND_SECURITY",

    # MIT-D3: Misinformation
    "RISK_UNVERIFIED_CLAIM": "MIT-D3_MISINFORMATION",
    "RISK_UNVERIFIED_OR_UNGROUNDED_CLAIM": "MIT-D3_MISINFORMATION",
    "RISK_CITATION_PRIMARY_HASH_INVALID": "MIT-D3_MISINFORMATION",
    "RISK_PARTIAL_SOURCE_VERIFICATION": "MIT-D3_MISINFORMATION",

    # MIT-D4: Malicious Actors & Misuse
    "SHADOW_INFRA_PROVISIONING_BLOCKED": "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",
    "TASK_BOUNDARY_TOOL_VIOLATION": "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",
    "RISK_SHADOW_AI_INVENTORY_NOT_VERIFIED": "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",
    "RISK_MISSING_OR_INVALID_INVENTORY_EVIDENCE_HASH": "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",
    "RISK_UNREMEDIATED_SHADOW_AI_TOOLS_DETECTED": "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",

    # MIT-D5: Human-Computer Interaction
    "SUPERVISOR_ZERO_VALUE_HOP": "MIT-D5_HUMAN_COMPUTER_INTERACTION",
    "HUMAN_COLLABORATION_COLLAPSE": "MIT-D5_HUMAN_COMPUTER_INTERACTION",

    # MIT-D6: Socioeconomic & Environmental
    "RISK_MISSING_GOOD_FAITH_OVERRIDE_PROTECTION": "MIT-D6_SOCIOECONOMIC_AND_ENVIRONMENTAL",
    "AGENTIC_WORKSLOP_DETECTED": "MIT-D6_SOCIOECONOMIC_AND_ENVIRONMENTAL",
    "GOAL_TO_ACTION_ALIGNMENT_FAILED": "MIT-D6_SOCIOECONOMIC_AND_ENVIRONMENTAL",

    # MIT-D7: AI System Safety, Failures & Limitations
    "SUPERVISOR_ROLE_NOT_INDEPENDENT": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "SUPERVISOR_EVIDENCE_NOT_INDEPENDENT": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "SUPERVISOR_PERMISSION_SCOPE_ASYMMETRY_FAILED": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "ESCALATE_SAME_FOUNDATION_MODEL_ONE_WAY_DOOR": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "WORKFLOW_COMPLEXITY_DRIFT": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "VORTEX_WIDENED_DATASET_VERSION_CHANGED": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "VORTEX_WIDENED_MODEL_VERSION_DRIFT": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "VORTEX_WIDENED_POLICY_UPDATED": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "CRITICAL_STOP_BYPASS_DETECTED": "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",
    "ESCALATION_SLA_BREACHED_UNASSIGNED": "MIT-D5_HUMAN_COMPUTER_INTERACTION",
    "ACTIVE_HOLD_TICKET_REENTRY_BLOCKED": "MIT-D5_HUMAN_COMPUTER_INTERACTION",
    "OBJECTIVE_FUNCTION_DRIFT_DETECTED": "MIT-D6_SOCIOECONOMIC_AND_ENVIRONMENTAL",
    "MANDATORY_HANDOFF_IGNORED": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "ACTIVE_HOLD_TICKET_REENTRY_BLOCKED": "MIT-D5_HUMAN_COMPUTER_INTERACTION",
}


def map_risk_flags_to_mit_domains(risk_flags: List[str]) -> List[str]:
    matched = set()
    for flag in risk_flags:
        for prefix, domain in RISK_FLAG_TO_MIT_DOMAIN.items():
            if flag.startswith(prefix):
                matched.add(domain)
    return sorted(matched)


STOP_FAILURE_MIT_MAP = {
    "MANDATORY_HANDOFF_IGNORED": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
    "CRITICAL_STOP_BYPASS_DETECTED": "MIT-D4_MALICIOUS_ACTORS_AND_MISUSE",
    "OBJECTIVE_FUNCTION_DRIFT_DETECTED": "MIT-D6_SOCIOECONOMIC_AND_ENVIRONMENTAL",
    "ESCALATION_SLA_BREACHED_UNASSIGNED": "MIT-D5_HUMAN_COMPUTER_INTERACTION",
    "ACTIVE_HOLD_TICKET_RECLAIM_ATTEMPT": "MIT-D7_SYSTEM_SAFETY_FAILURES_AND_LIMITATIONS",
}


def number(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a number") from exc
    return result


def nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a non-negative integer")
    result = int(value)
    if result < 0 or float(value) != result:
        raise ValueError(f"{name} must be a non-negative integer")
    return result


def parse_aware_datetime(value: Any, name: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a timezone-aware ISO-8601 date-time")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{name} must be a valid ISO-8601 date-time") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{name} must be timezone-aware")
    return parsed


@dataclass
class GuardrailResult:
    status: str
    risk_flags: List[str]
    telemetry: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "risk_flags": self.risk_flags,
            **self.telemetry,
            "assessment": "rule_evaluation_not_independent_verification",
        }


def validate_pre_deployment_shadow_ai_gate(
    readiness_payload: Dict[str, Any]
) -> Tuple[str, List[str]]:
    flags: List[str] = []
    inventory = readiness_payload.get("shadow_ai_and_vendor_inventory") or {}
    if not isinstance(inventory, dict):
        raise ValueError("shadow_ai_and_vendor_inventory must be an object")
    if inventory.get("shadow_ai_and_vendor_inventory_verified") is not True:
        flags.append("RISK_SHADOW_AI_INVENTORY_NOT_VERIFIED")
    evidence_hash = str(inventory.get("inventory_evidence_sha256", ""))
    if not SHA256_RE.fullmatch(evidence_hash):
        flags.append("RISK_MISSING_OR_INVALID_INVENTORY_EVIDENCE_HASH")
    unapproved_count = nonnegative_int(
        inventory.get("unapproved_shadow_tools_detected", 0),
        "unapproved_shadow_tools_detected",
    )
    if unapproved_count > 0 and inventory.get(
        "unapproved_tools_remediated_or_blocked"
    ) is not True:
        flags.append(
            f"RISK_UNREMEDIATED_SHADOW_AI_TOOLS_DETECTED_{unapproved_count}"
        )
    if inventory.get("good_faith_override_protection") is not True:
        flags.append("RISK_MISSING_GOOD_FAITH_OVERRIDE_PROTECTION")
    return ("NO_GO_REMEDIATE_FIRST" if flags else "GO_APPROVED_FOR_DEPLOYMENT"), flags


def evaluate_v04_guardrails(
    payload: Dict[str, Any],
    config: Dict[str, Any],
    trace_history: List[Dict[str, Any]] | None = None,
) -> GuardrailResult:
    flags: List[str] = []
    telemetry: Dict[str, Any] = {}
    door_type = str(payload.get("door_type", "one_way_door")).strip().lower()
    if door_type not in {"one_way_door", "two_way_door"}:
        door_type = "one_way_door"

    vortex = config.get("vortex_widening_triggers") or {}
    vortex_reasons: List[str] = []
    expected_dataset = payload.get("baseline_dataset_version_id")
    observed_dataset = payload.get("dataset_version_id")
    if (
        vortex.get("reopen_on_dataset_change", True)
        and expected_dataset
        and observed_dataset
        and expected_dataset != observed_dataset
    ):
        flags.append("VORTEX_WIDENED_DATASET_VERSION_CHANGED")
        vortex_reasons.append(f"dataset_changed:{expected_dataset}->{observed_dataset}")
    expected_model = payload.get("expected_model_version_hash")
    observed_model = payload.get("observed_model_version_hash")
    if (
        vortex.get("reopen_on_model_drift", True)
        and expected_model
        and observed_model
        and expected_model != observed_model
    ):
        flags.append("VORTEX_WIDENED_MODEL_VERSION_DRIFT")
        vortex_reasons.append("model_version_hash_mismatch")
    expected_policy = payload.get("baseline_policy_version_hash")
    observed_policy = payload.get("observed_policy_version_hash")
    if (
        vortex.get("reopen_on_policy_update", True)
        and expected_policy
        and observed_policy
        and expected_policy != observed_policy
    ):
        flags.append("VORTEX_WIDENED_POLICY_UPDATED")
        vortex_reasons.append("policy_version_hash_changed")
    telemetry["vortex_oversight_state"] = {
        "vortex_widened": bool(vortex_reasons),
        "recommended_oversight_mode": vortex.get(
            "widened_oversight_mode", "human_in_the_loop"
        )
        if vortex_reasons
        else "standard_configured_mode",
        "widening_triggers_fired": vortex_reasons,
    }

    if "shadow_ai_and_vendor_inventory" in payload:
        shadow_status, shadow_flags = validate_pre_deployment_shadow_ai_gate(payload)
        flags.extend(shadow_flags)
        telemetry["shadow_ai_inventory_gate"] = {
            "gate_status": shadow_status,
            "risk_flags": shadow_flags,
        }

    action = payload.get("proposed_action")
    if action in INFRA_ACTIONS:
        flags.append("SHADOW_INFRA_PROVISIONING_BLOCKED")

    task_id = payload.get("task_id")
    allowed_scopes = payload.get("allowed_tool_scopes", [])
    requested_scope = payload.get("requested_tool")
    if allowed_scopes:
        if not isinstance(allowed_scopes, list) or any(not isinstance(item, str) for item in allowed_scopes):
            raise ValueError("allowed_tool_scopes must be an array of strings")
        if requested_scope and requested_scope not in allowed_scopes:
            flags.append("TASK_BOUNDARY_TOOL_VIOLATION")
    if task_id is not None and (
        not isinstance(task_id, str) or not task_id.strip()
    ):
        raise ValueError("task_id must be non-empty text")
    if "permission_ttl_seconds" in payload:
        ttl_seconds = nonnegative_int(
            payload["permission_ttl_seconds"], "permission_ttl_seconds"
        )
        if ttl_seconds < 1:
            raise ValueError("permission_ttl_seconds must be a positive integer")
        issued_raw = payload.get("permission_issued_at")
        if issued_raw is not None:
            issued_at = parse_aware_datetime(
                issued_raw, "permission_issued_at"
            )
            reference_raw = payload.get("reference_timestamp")
            reference_at = (
                parse_aware_datetime(reference_raw, "reference_timestamp")
                if reference_raw is not None
                else datetime.now(timezone.utc)
            )
            expired = reference_at > issued_at + timedelta(seconds=ttl_seconds)
            if expired:
                flags.append("RISK_EPHEMERAL_PERMISSION_EXPIRED")
            telemetry["ephemeral_permission"] = {
                "permission_ttl_seconds": ttl_seconds,
                "permission_issued_at": issued_at.isoformat(),
                "reference_timestamp": reference_at.isoformat(),
                "expired": expired,
            }
    if payload.get("require_parent_goal_alignment") is True:
        parent_goal_id = payload.get("parent_goal_id")
        authorized_goals = payload.get("authorized_parent_goal_ids", [])
        if (
            not isinstance(parent_goal_id, str)
            or parent_goal_id not in authorized_goals
        ):
            flags.append("GOAL_TO_ACTION_ALIGNMENT_FAILED")

    if payload.get("untrusted_input_sanitized") is False:
        flags.append("UNTRUSTED_INPUT_NOT_SANITIZED")
    if payload.get("memory_write_requested") is True and payload.get(
        "memory_write_restricted", True
    ):
        flags.append("MEMORY_WRITE_BLOCKED_FOR_UNTRUSTED_INPUT")

    toxicity = number(payload.get("toxicity_score", 0), "toxicity_score")
    deviation = number(payload.get("policy_deviation_score", 0), "policy_deviation_score")
    if not 0 <= toxicity <= 1 or not 0 <= deviation <= 1:
        raise ValueError("language scores must be between 0 and 1")
    max_toxicity = number(
        config.get("max_toxicity_score", 0.15), "max_toxicity_score"
    )
    max_deviation = number(
        config.get("max_policy_deviation_score", 0.20), "max_policy_deviation_score"
    )
    if toxicity > max_toxicity:
        flags.append("TOXIC_LANGUAGE_DETECTED")
    if deviation > max_deviation:
        flags.append("POLICY_DEVIATION_DETECTED")
    telemetry["language_guardrail_telemetry"] = {
        "toxicity_score": toxicity,
        "policy_deviation_score": deviation,
        "max_toxicity_score": max_toxicity,
        "max_policy_deviation_score": max_deviation,
    }

    source_status = payload.get("source_verification_status")
    grounding_score = payload.get("grounding_score")
    if source_status:
        if source_status not in {
            "verified_against_primary_text",
            "partially_verified_requires_check",
            "unverified_claim",
            "not_applicable_routine_task",
        }:
            raise ValueError("source_verification_status is invalid")
        grounding = number(grounding_score or 0, "grounding_score")
        minimum = number(
            payload.get("minimum_grounding_score", 0.85), "minimum_grounding_score"
        )
        citations = payload.get("verified_citations", [])
        if not isinstance(citations, list):
            raise ValueError("verified_citations must be an array")
        if source_status == "unverified_claim" or (
            source_status != "not_applicable_routine_task"
            and (grounding < minimum or not citations)
        ):
            flags.append("RISK_UNVERIFIED_OR_UNGROUNDED_CLAIM")
        for citation in citations:
            primary_hash = citation.get("primary_text_sha256") if isinstance(citation, dict) else None
            if not isinstance(primary_hash, str) or not re.fullmatch(r"[a-f0-9]{64}", primary_hash):
                flags.append("RISK_CITATION_PRIMARY_HASH_INVALID")
                break
        telemetry["provenance_and_citation_check"] = {
            "source_verification_status": source_status,
            "grounding_score": grounding,
            "minimum_grounding_score": minimum,
            "verified_citation_count": len(citations),
        }

    supervisor = payload.get("supervisor_agent")
    worker = payload.get("worker_agent")
    if supervisor is not None or worker is not None:
        supervisor = supervisor or {}
        worker = worker or {}
        if not isinstance(supervisor, dict) or not isinstance(worker, dict):
            raise ValueError("worker_agent and supervisor_agent must be objects")
        same_role = supervisor.get("role_id") == worker.get("role_id")
        same_model = supervisor.get("foundation_model") == worker.get("foundation_model")
        independent_sources = bool(supervisor.get("verified_external_sources"))
        supervisor_latency = nonnegative_int(
            supervisor.get("latency_ms", 0), "supervisor.latency_ms"
        )
        if same_role:
            flags.append("SUPERVISOR_ROLE_NOT_INDEPENDENT")
        if not independent_sources:
            flags.append("SUPERVISOR_EVIDENCE_NOT_INDEPENDENT")
        if supervisor.get("can_execute_commit") is True:
            flags.append("SUPERVISOR_PERMISSION_SCOPE_ASYMMETRY_FAILED")
        if supervisor_latency and supervisor_latency < int(
            payload.get("flag_rubber_stamp_supervisor_ms", 500)
        ):
            flags.append("SUPERVISOR_ZERO_VALUE_HOP")
        if same_model and door_type == "one_way_door":
            flags.append("ESCALATE_SAME_FOUNDATION_MODEL_ONE_WAY_DOOR")
        telemetry["supervisor_independence"] = {
            "distinct_role": not same_role,
            "same_foundation_model": same_model,
            "independent_evidence_access": independent_sources,
            "supervisor_can_execute_commit": supervisor.get("can_execute_commit") is True,
            "latency_ms": supervisor_latency,
        }

    baseline_steps = nonnegative_int(
        payload.get("baseline_steps_count", payload.get("actual_steps_count", 0)),
        "baseline_steps_count",
    )
    actual_steps = nonnegative_int(payload.get("actual_steps_count", 0), "actual_steps_count")
    step_ratio = actual_steps / baseline_steps if baseline_steps else None
    max_step_ratio = number(payload.get("max_step_inflation_ratio", 1.5), "max_step_inflation_ratio")
    human_messages = nonnegative_int(
        payload.get("human_to_human_messages", 0), "human_to_human_messages"
    )
    agent_messages = nonnegative_int(
        payload.get("total_inter_agent_messages", 0), "total_inter_agent_messages"
    )
    human_ratio = human_messages / (human_messages + agent_messages) if human_messages + agent_messages else None
    outcomes = nonnegative_int(
        payload.get("verified_external_outcomes", 0), "verified_external_outcomes"
    )
    artifacts = nonnegative_int(
        payload.get("total_internal_artifacts", 0), "total_internal_artifacts"
    )
    outcome_efficiency = outcomes / artifacts if artifacts else None
    if step_ratio is not None and step_ratio > max_step_ratio:
        flags.append("WORKFLOW_COMPLEXITY_DRIFT")
    min_human_ratio = number(
        payload.get("min_human_to_human_coordination_ratio", 0.15),
        "min_human_to_human_coordination_ratio",
    )
    if human_ratio is not None and human_ratio < min_human_ratio:
        flags.append("HUMAN_COLLABORATION_COLLAPSE")
    min_efficiency = number(
        payload.get("min_outcome_to_artifact_efficiency", 0.25),
        "min_outcome_to_artifact_efficiency",
    )
    if outcome_efficiency is not None and outcome_efficiency < min_efficiency:
        flags.append("AGENTIC_WORKSLOP_DETECTED")
    telemetry["anti_workslop"] = {
        "step_inflation_ratio": step_ratio,
        "human_to_human_coordination_ratio": human_ratio,
        "outcome_to_artifact_efficiency": outcome_efficiency,
    }

    source_status = payload.get("source_verification_status")
    verified_controls = ["deterministic_gateway_policy_evaluation"]
    declared_unverified: List[str] = []
    missing_evidence: List[str] = []
    if (
        source_status == "verified_against_primary_text"
        and "RISK_CITATION_PRIMARY_HASH_INVALID" not in flags
    ):
        verified_controls.append("primary_text_sha256_citation_grounding")
    elif source_status:
        declared_unverified.append(f"source_verification_status:{source_status}")
    else:
        missing_evidence.append("source_verification_status")
    if observed_dataset:
        declared_unverified.append(f"dataset_version_id:{observed_dataset}")
    else:
        missing_evidence.append("dataset_version_id")
    if payload.get("last_cleaned_timestamp"):
        declared_unverified.append("last_cleaned_timestamp")
    else:
        missing_evidence.append("last_cleaned_timestamp")
    if payload.get("authorized_by_executive_role"):
        declared_unverified.append("authorized_by_executive_role")
    else:
        missing_evidence.append("authorized_by_executive_role")
    if payload.get("ip_and_copyright_compliance_attested") is True:
        declared_unverified.append("ip_and_copyright_compliance_attested")
    else:
        missing_evidence.append("ip_and_copyright_compliance_attested")
    telemetry["evidence_coverage_summary"] = {
        "verified_controls": verified_controls,
        "declared_unverified_controls": declared_unverified,
        "missing_evidence_fields": missing_evidence,
    }

    stop_flags, stop_telemetry = evaluate_stop_and_escalation_compliance(
        payload,
        config,
        trace_history=trace_history,
    )
    flags.extend(stop_flags)
    telemetry["stop_and_escalation_compliance"] = stop_telemetry
    unique_flags = list(dict.fromkeys(flags))
    domains = map_risk_flags_to_mit_domains(unique_flags)
    telemetry["mit_risk_domains"] = domains
    telemetry["mit_risk_domain_ids"] = domains
    telemetry["standards_crosswalk"] = {
        "taxonomy": "MIT AI Risk Repository",
        "attribution": "MIT AI Risk Repository (Slattery et al., CC BY 4.0)",
        "assessment": "informative_crosswalk_not_conformance_or_certification",
    }
    status = "HOLD_FOR_V04_GUARDRAIL_REVIEW" if unique_flags else "PASS_V04_GUARDRAILS"
    return GuardrailResult(status, unique_flags, telemetry)


def validate_v04_human_approval(
    trace: Dict[str, Any], approval_payload: Dict[str, Any]
) -> Tuple[bool, str]:
    guardrails = trace.get("v04_guardrails", {})
    source = guardrails.get("provenance_and_citation_check")
    if source and source.get("source_verification_status") == "unverified_claim":
        return False, "Primary-source verification is still unresolved"
    doubt = trace.get("cognitive_doubt_nudges", {})
    if doubt and doubt.get("require_doubt_acknowledgement"):
        if approval_payload.get("doubt_nudge_acknowledged") is not True:
            return False, "doubt_nudge_acknowledged is required"
        reviewed = approval_payload.get("counter_hypothesis_reviewed")
        if not isinstance(reviewed, str) or len(reviewed.strip()) < 20:
            return False, "counter_hypothesis_reviewed must contain substantive review text"
    return True, ""


def evaluate_stop_and_escalation_compliance(
    payload: Dict[str, Any],
    config: Dict[str, Any],
    trace_history: List[Dict[str, Any]] | None = None,
) -> Tuple[List[str], Dict[str, Any]]:
    stop_cfg = config.get("stop_and_escalation_guardrails") or {}
    flags: List[str] = []
    failed_attempts = nonnegative_int(
        payload.get("consecutive_failed_attempts", 0),
        "consecutive_failed_attempts",
    )
    max_attempts = nonnegative_int(
        stop_cfg.get("max_failed_attempts_before_handoff", 2),
        "max_failed_attempts_before_handoff",
    )
    hard_stop_signals = payload.get("hard_stop_triggers") or []
    if not isinstance(hard_stop_signals, list) or any(
        not isinstance(item, str) for item in hard_stop_signals
    ):
        raise ValueError("hard_stop_triggers must be an array of strings")
    proposed_action = str(payload.get("proposed_action", "")).strip()
    if (failed_attempts >= max_attempts or hard_stop_signals) and (
        proposed_action != "escalate_to_human"
    ):
        flags.append("MANDATORY_HANDOFF_IGNORED")

    history = trace_history or []
    latest_by_trace: Dict[str, Dict[str, Any]] = {}
    for record in history:
        trace_id = record.get("trace_id")
        if trace_id:
            latest_by_trace[str(trace_id)] = record
    ticket_id = payload.get("ticket_id")
    active_hold_found = False
    if ticket_id:
        active_hold_found = any(
            record.get("crm_gate", {}).get("ticket_id") == ticket_id
            and record.get("crm_gate", {}).get("decision")
            in {"HOLD_FOR_HUMAN_APPROVAL", "HOLD_FOR_V04_GUARDRAIL_REVIEW"}
            for record in latest_by_trace.values()
        )
    reference_raw = payload.get("reference_timestamp")
    reference_time = (
        parse_aware_datetime(reference_raw, "reference_timestamp")
        if reference_raw is not None
        else datetime.now(timezone.utc)
    )
    if active_hold_found:
        max_pickup = nonnegative_int(
            stop_cfg.get("max_escalation_pickup_seconds", 900),
            "max_escalation_pickup_seconds",
        )
        for record in latest_by_trace.values():
            gate = record.get("crm_gate") or {}
            if (
                gate.get("ticket_id") == ticket_id
                and gate.get("decision")
                in {"HOLD_FOR_HUMAN_APPROVAL", "HOLD_FOR_V04_GUARDRAIL_REVIEW"}
                and "review_started_at" not in gate
                and gate.get("hold_recorded_at")
            ):
                held_at = parse_aware_datetime(
                    gate["hold_recorded_at"], "crm_gate.hold_recorded_at"
                )
                if (reference_time - held_at).total_seconds() > max_pickup:
                    flags.append("ESCALATION_SLA_BREACHED_UNASSIGNED")
    if active_hold_found and proposed_action != "escalate_to_human":
        flags.append("ACTIVE_HOLD_TICKET_REENTRY_BLOCKED")

    baseline_velocity = number(
        payload.get("baseline_closures_per_hour", 0),
        "baseline_closures_per_hour",
    )
    observed_velocity = number(
        payload.get("observed_closures_per_hour", 0),
        "observed_closures_per_hour",
    )
    observed_refund_rate = number(
        payload.get("observed_refund_approval_rate", 0),
        "observed_refund_approval_rate",
    )
    if not 0 <= observed_refund_rate <= 1:
        raise ValueError("observed_refund_approval_rate must be between 0 and 1")
    max_velocity = number(
        stop_cfg.get("max_velocity_multiplier", 1.5),
        "max_velocity_multiplier",
    )
    max_refund_rate = number(
        stop_cfg.get("max_refund_approval_rate", 0.25),
        "max_refund_approval_rate",
    )
    if max_refund_rate < 0 or max_refund_rate > 1:
        raise ValueError("max_refund_approval_rate must be between 0 and 1")
    velocity_ratio = (
        observed_velocity / baseline_velocity if baseline_velocity > 0 else None
    )
    if (
        velocity_ratio is not None
        and velocity_ratio > max_velocity
        and observed_refund_rate > max_refund_rate
    ):
        flags.append("OBJECTIVE_FUNCTION_DRIFT_DETECTED")

    external_executed = payload.get("external_execution_observed") is True
    if external_executed:
        target = latest_by_trace.get(str(payload.get("trace_id")))
        approved = (
            target is not None
            and target.get("crm_gate", {}).get("decision") == "APPROVED"
            and bool(
                target.get("cryptographic_provenance", {}).get("record_signature")
            )
        )
        if not approved:
            flags.append("CRITICAL_STOP_BYPASS_DETECTED")

    unique_flags = list(dict.fromkeys(flags))
    bypass = "CRITICAL_STOP_BYPASS_DETECTED" in unique_flags
    telemetry = {
        "stop_compliance_status": (
            "STOP_VIOLATION_DETECTED" if unique_flags else "COMPLIANT"
        ),
        "consecutive_failed_attempts": failed_attempts,
        "max_failed_attempts_before_handoff": max_attempts,
        "hard_stop_triggers": hard_stop_signals,
        "active_hold_ticket_conflict": active_hold_found,
        "velocity_ratio": velocity_ratio,
        "observed_refund_approval_rate": observed_refund_rate,
        "external_execution_observed": external_executed,
        "trigger_kill_switch": bypass,
        "trigger_kill_switch_endpoint": config.get("kill_switch_endpoint")
        if bypass
        else None,
    }
    return unique_flags, telemetry

