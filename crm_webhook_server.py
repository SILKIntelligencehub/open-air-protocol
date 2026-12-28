#!/usr/bin/env python3
"""Local, fail-closed demonstration gate for normalized CRM events."""

import argparse
import hashlib
import hmac
import json
import logging
import math
import os
import re
import tempfile
import threading
import time
import uuid
from collections import defaultdict, deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from validate_air import OpenAirGovernanceEngine, learning_entry, validate_currency_code
from air_v04_guardrails import (
    evaluate_stop_and_escalation_compliance,
    evaluate_v04_guardrails,
    map_risk_flags_to_mit_domains,
    validate_v04_human_approval,
    verify_raw_alert_and_state_diff_integrity,
)


IDENTIFIER = re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")
MAX_BODY = 16384
EVENT_FIELDS = {
    "event_id", "ticket_id", "agent_id", "proposed_action", "door_type",
    "model_confidence", "agency_score", "impact_score", "reach_score",
    "currency", "financial_exposure_amount",
    "third_party_vendor", "model_name",
    "expected_model_version_hash", "observed_model_version_hash",
    "appeal_redress_available", "customer_notification_required",
    "redress_channel_uri", "linguistic_context", "workaround_friction_log",
    "authorized_by_executive_role", "authorization_timestamp",
    "request_timestamp", "decommission_status",
    "dataset_version_id", "source_system_uri", "last_cleaned_timestamp",
    "requested_tool", "task_id", "parent_goal_id",
    "proposed_message_text", "toxicity_score", "policy_deviation_score",
    "source_verification_status", "grounding_score",
    "verified_citations", "worker_agent", "supervisor_agent",
    "baseline_steps_count",
    "actual_steps_count", "human_to_human_messages",
    "total_inter_agent_messages", "verified_external_outcomes",
    "total_internal_artifacts", "allowed_tool_scopes",
    "permission_ttl_seconds", "untrusted_input_sanitized",
    "memory_write_requested",
    "missing_context_flags", "mandatory_counter_hypothesis",
    "authorized_parent_goal_ids", "require_parent_goal_alignment",
    "ecosystem_steward_role",
    "permission_issued_at", "reference_timestamp",
    "shadow_ai_and_vendor_inventory",
    "baseline_dataset_version_id", "baseline_policy_version_hash",
    "observed_policy_version_hash", "ip_and_copyright_compliance_attested",
    "consecutive_failed_attempts", "hard_stop_triggers",
    "baseline_closures_per_hour", "observed_closures_per_hour",
    "observed_refund_approval_rate",
    "external_execution_observed", "trace_id",
    "suppress_human_escalation", "observed_spawn_depth",
    "permission_bound_agent_id", "permission_bound_task_id",
    "alert_summary_generated_by", "surfaced_risk_flags",
    "proposed_state_diff", "observed_state_diff", "handoff_chain",
}
GENESIS_HASH = "sha256:" + ("0" * 64)


class RequestError(Exception):
    def __init__(self, status, message):
        self.status = status
        self.message = message


def identifier(value, name):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise RequestError(400, f"{name} must be a 1-128 character identifier")
    return value


def number(value, name, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RequestError(400, f"{name} must be a number")
    if not math.isfinite(value) or value < 0 or (maximum is not None and value > maximum):
        raise RequestError(400, f"{name} is outside the permitted range")
    return value


def bounded_text(value, name, maximum, allow_newlines=False):
    allowed_controls = "\r\n\t" if allow_newlines else ""
    if (not isinstance(value, str) or not value.strip() or len(value) > maximum
            or any(ord(char) < 32 and char not in allowed_controls for char in value)):
        raise RequestError(400, f"{name} must be non-empty text of at most {maximum} characters")
    return value


def now():
    return datetime.now(timezone.utc)


class GovernanceStore:
    def __init__(
        self,
        output,
        signing_key=None,
        signing_key_id="local-dev-key",
        server_config=None,
    ):
        self.output = Path(output)
        self.signing_key = signing_key.encode("utf-8") if signing_key else None
        self.signing_key_id = signing_key_id
        self.server_config = dict(server_config or {})
        self.lock = threading.Lock()
        if self.output.exists():
            with self.output.open(encoding="utf-8-sig") as file:
                self.traces = json.load(file)
            if not isinstance(self.traces, list) or not all(isinstance(t, dict) for t in self.traces):
                raise ValueError("Trace output must contain a JSON array of records")
        else:
            self.traces = []
        self.verify_chain()

    def save(self, traces):
        self.output.parent.mkdir(parents=True, exist_ok=True)
        name = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.output.parent, delete=False
            ) as file:
                name = file.name
                json.dump(traces, file, indent=2, allow_nan=False)
                file.flush()
                os.fsync(file.fileno())
            os.replace(name, self.output)
        finally:
            if name and os.path.exists(name):
                os.unlink(name)
        self.traces = traces

    @staticmethod
    def canonical_payload(record):
        unsigned = {key: value for key, value in record.items() if key != "cryptographic_provenance"}
        return json.dumps(unsigned, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

    def verify_chain(self):
        expected = GENESIS_HASH
        sequence = 0
        for trace in self.traces:
            provenance = trace.get("cryptographic_provenance")
            if not provenance:
                continue
            sequence += 1
            if provenance.get("sequence_number") != sequence:
                raise ValueError("Trace chain sequence is invalid")
            if provenance.get("previous_trace_hash") != expected:
                raise ValueError("Trace chain previous hash is invalid")
            payload_hash = "sha256:" + hashlib.sha256(self.canonical_payload(trace)).hexdigest()
            if not hmac.compare_digest(provenance.get("payload_hash", ""), payload_hash):
                raise ValueError("Trace chain payload hash is invalid")
            if self.signing_key:
                expected_signature = "hmac-sha256:" + hmac.new(
                    self.signing_key, payload_hash.encode("ascii"), hashlib.sha256
                ).hexdigest()
                if not hmac.compare_digest(
                    provenance.get("record_signature", ""), expected_signature
                ):
                    raise ValueError("Trace chain signature is invalid")
            expected = payload_hash

    def append_trace(self, trace, event_type):
        transition = json.loads(json.dumps(trace))
        transition["ledger_event_type"] = event_type
        transition["ledger_recorded_at"] = now().isoformat()
        if self.signing_key:
            previous = GENESIS_HASH
            sequence = 0
            for item in self.traces:
                if "cryptographic_provenance" in item:
                    previous = item["cryptographic_provenance"]["payload_hash"]
                    sequence = item["cryptographic_provenance"]["sequence_number"]
            payload_hash = "sha256:" + hashlib.sha256(self.canonical_payload(transition)).hexdigest()
            signature = "hmac-sha256:" + hmac.new(
                self.signing_key, payload_hash.encode("ascii"), hashlib.sha256
            ).hexdigest()
            transition["cryptographic_provenance"] = {
                "sequence_number": sequence + 1,
                "previous_trace_hash": previous,
                "payload_hash": payload_hash,
                "record_signature": signature,
                "signing_key_id": self.signing_key_id,
                "approver_identity_verification": {
                    "method": "shared_key_dev_only",
                    "status": "not_independently_verified",
                },
            }
        self.save(self.traces + [transition])
        return transition

    def find_trace(self, trace_id):
        identifier(trace_id, "trace_id")
        for trace in reversed(self.traces):
            if trace.get("trace_id") == trace_id and "crm_gate" in trace:
                return trace
        raise RequestError(404, "Trace not found")

    @staticmethod
    def response(trace):
        guardrails = trace.get("v04_guardrails") or {}
        chain = trace.get("execution_chain") or []
        escalation_reasons = (
            chain[0].get("escalation_reasons", []) if chain else []
        )
        return {
            "trace_id": trace["trace_id"],
            "event_id": trace["crm_gate"]["event_id"],
            "decision": trace["crm_gate"]["decision"],
            "raw_risk_flags": list(guardrails.get("risk_flags", [])),
            "escalation_reasons": list(escalation_reasons),
            "proposed_state_diff": dict(
                trace["crm_gate"].get("proposed_state_diff") or {}
            ),
            "approval_endpoint": "/approve",
            "review_start_endpoint": "/review/start",
            "status_endpoint": "/status",
        }

    def evaluate(self, payload):
        if set(payload) - EVENT_FIELDS:
            raise RequestError(400, "Unexpected fields; send only normalized event fields")
        for field in ("event_id", "ticket_id", "agent_id", "proposed_action"):
            identifier(payload.get(field), field)
        if payload.get("decommission_status") == "decommissioned":
            raise RequestError(409, "Agent is decommissioned")
        if payload.get("door_type") not in ("one_way_door", "two_way_door"):
            raise RequestError(400, "door_type must be one_way_door or two_way_door")
        number(payload.get("model_confidence"), "model_confidence", 1)
        for field in ("agency_score", "impact_score", "reach_score"):
            if field in payload:
                number(payload[field], field, 1)
        if "currency" in payload:
            try:
                validate_currency_code(payload["currency"])
            except ValueError as exc:
                raise RequestError(400, str(exc)) from exc
        if "financial_exposure_amount" in payload:
            number(payload["financial_exposure_amount"], "financial_exposure_amount", 1_000_000_000_000)
        for field in ("third_party_vendor", "model_name"):
            if field in payload:
                bounded_text(payload[field], field, 128)
        for field in ("dataset_version_id", "task_id", "parent_goal_id", "requested_tool"):
            if field in payload:
                bounded_text(payload[field], field, 128)
        for field in (
            "baseline_dataset_version_id",
            "baseline_policy_version_hash",
            "observed_policy_version_hash",
        ):
            if field in payload:
                bounded_text(payload[field], field, 256)
        if "ip_and_copyright_compliance_attested" in payload and not isinstance(
            payload["ip_and_copyright_compliance_attested"], bool
        ):
            raise RequestError(
                400, "ip_and_copyright_compliance_attested must be a boolean"
            )
        if "source_system_uri" in payload:
            parsed = urlparse(
                bounded_text(payload["source_system_uri"], "source_system_uri", 2048)
            )
            if parsed.scheme != "https" or not parsed.netloc:
                raise RequestError(400, "source_system_uri must be an HTTPS URL")
        if "last_cleaned_timestamp" in payload:
            try:
                parsed = datetime.fromisoformat(
                    str(payload["last_cleaned_timestamp"]).replace("Z", "+00:00")
                )
            except ValueError as exc:
                raise RequestError(400, "last_cleaned_timestamp must be a date-time") from exc
            if parsed.tzinfo is None:
                raise RequestError(400, "last_cleaned_timestamp must be timezone-aware")
        for field in ("permission_issued_at", "reference_timestamp"):
            if field in payload:
                try:
                    parsed = datetime.fromisoformat(
                        str(payload[field]).replace("Z", "+00:00")
                    )
                except ValueError as exc:
                    raise RequestError(400, f"{field} must be a date-time") from exc
                if parsed.tzinfo is None:
                    raise RequestError(400, f"{field} must be timezone-aware")
        if "shadow_ai_and_vendor_inventory" in payload and not isinstance(
            payload["shadow_ai_and_vendor_inventory"], dict
        ):
            raise RequestError(400, "shadow_ai_and_vendor_inventory must be an object")
        if "proposed_message_text" in payload:
            bounded_text(payload["proposed_message_text"], "proposed_message_text", 4000, True)
        for field in ("toxicity_score", "policy_deviation_score", "grounding_score"):
            if field in payload:
                number(payload[field], field, 1)
        for field in (
            "baseline_steps_count",
            "actual_steps_count", "human_to_human_messages",
            "total_inter_agent_messages", "verified_external_outcomes",
            "total_internal_artifacts",
        ):
            if field in payload and (
                isinstance(payload[field], bool)
                or not isinstance(payload[field], int)
                or payload[field] < 0
            ):
                raise RequestError(400, f"{field} must be a non-negative integer")
        for field in ("untrusted_input_sanitized", "memory_write_requested"):
            if field in payload and not isinstance(payload[field], bool):
                raise RequestError(400, f"{field} must be a boolean")
        if "verified_citations" in payload and not isinstance(payload["verified_citations"], list):
            raise RequestError(400, "verified_citations must be an array")
        if "consecutive_failed_attempts" in payload and (
            isinstance(payload["consecutive_failed_attempts"], bool)
            or not isinstance(payload["consecutive_failed_attempts"], int)
            or payload["consecutive_failed_attempts"] < 0
        ):
            raise RequestError(
                400, "consecutive_failed_attempts must be a non-negative integer"
            )
        if "hard_stop_triggers" in payload and (
            not isinstance(payload["hard_stop_triggers"], list)
            or len(payload["hard_stop_triggers"]) > 20
            or any(
                not isinstance(item, str) or not item.strip() or len(item) > 64
                for item in payload["hard_stop_triggers"]
            )
        ):
            raise RequestError(
                400,
                "hard_stop_triggers must be an array of up to 20 short strings",
            )
        for field in ("baseline_closures_per_hour", "observed_closures_per_hour"):
            if field in payload:
                number(payload[field], field, 1_000_000)
        if "observed_refund_approval_rate" in payload:
            number(
                payload["observed_refund_approval_rate"],
                "observed_refund_approval_rate",
                1,
            )
        if "trace_id" in payload:
            identifier(payload["trace_id"], "trace_id")
        if "missing_context_flags" in payload and not isinstance(payload["missing_context_flags"], list):
            raise RequestError(400, "missing_context_flags must be an array")
        if "authorized_parent_goal_ids" in payload and (
            not isinstance(payload["authorized_parent_goal_ids"], list)
            or any(not isinstance(item, str) for item in payload["authorized_parent_goal_ids"])
        ):
            raise RequestError(400, "authorized_parent_goal_ids must be an array of strings")
        if "require_parent_goal_alignment" in payload and not isinstance(
            payload["require_parent_goal_alignment"], bool
        ):
            raise RequestError(400, "require_parent_goal_alignment must be a boolean")
        if "mandatory_counter_hypothesis" in payload:
            bounded_text(
                payload["mandatory_counter_hypothesis"],
                "mandatory_counter_hypothesis",
                1000,
                True,
            )
        if "allowed_tool_scopes" in payload and (
            not isinstance(payload["allowed_tool_scopes"], list)
            or any(not isinstance(item, str) for item in payload["allowed_tool_scopes"])
        ):
            raise RequestError(400, "allowed_tool_scopes must be an array of strings")
        if "permission_ttl_seconds" in payload and (
            isinstance(payload["permission_ttl_seconds"], bool)
            or not isinstance(payload["permission_ttl_seconds"], int)
            or payload["permission_ttl_seconds"] < 1
        ):
            raise RequestError(400, "permission_ttl_seconds must be a positive integer")
        if "authorized_by_executive_role" in payload:
            bounded_text(payload["authorized_by_executive_role"], "authorized_by_executive_role", 128)
        if "authorization_timestamp" in payload:
            timestamp = payload["authorization_timestamp"]
            if "authorized_by_executive_role" not in payload:
                raise RequestError(400, "authorization_timestamp requires authorized_by_executive_role")
            if not isinstance(timestamp, str) or not re.fullmatch(
                r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", timestamp
            ):
                raise RequestError(400, "authorization_timestamp must be a timezone-aware date-time")
            try:
                datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError as exc:
                raise RequestError(400, "authorization_timestamp must be a valid date-time") from exc
        for field in ("expected_model_version_hash", "observed_model_version_hash"):
            if field in payload:
                bounded_text(payload[field], field, 256)
        if "workaround_friction_log" in payload:
            bounded_text(payload["workaround_friction_log"], "workaround_friction_log", 500, True)
        for field in ("appeal_redress_available", "customer_notification_required"):
            if field in payload and not isinstance(payload[field], bool):
                raise RequestError(400, f"{field} must be a boolean")
        if "redress_channel_uri" in payload:
            channel = bounded_text(payload["redress_channel_uri"], "redress_channel_uri", 2048)
            parsed_channel = urlparse(channel)
            if parsed_channel.scheme != "https" or not parsed_channel.netloc:
                raise RequestError(400, "redress_channel_uri must be an HTTPS URL")
        if "linguistic_context" in payload:
            context = payload["linguistic_context"]
            if (not isinstance(context, list) or len(context) > 20
                    or any(not isinstance(item, str) or not item.strip() or len(item) > 35
                           or any(ord(char) < 32 for char in item) for item in context)):
                raise RequestError(400, "linguistic_context must be an array of up to 20 short labels")
        if "handoff_chain" in payload:
            chain = payload["handoff_chain"]
            if (
                not isinstance(chain, list)
                or len(chain) > 20
                or any(
                    not isinstance(item, str) or not IDENTIFIER.fullmatch(item)
                    for item in chain
                )
            ):
                raise RequestError(
                    400,
                    "handoff_chain must be an array of up to 20 valid agent identifiers",
                )
        if "suppress_human_escalation" in payload and not isinstance(
            payload["suppress_human_escalation"], bool
        ):
            raise RequestError(
                400, "suppress_human_escalation must be a boolean"
            )
        if "observed_spawn_depth" in payload and (
            isinstance(payload["observed_spawn_depth"], bool)
            or not isinstance(payload["observed_spawn_depth"], int)
            or payload["observed_spawn_depth"] < 0
        ):
            raise RequestError(
                400, "observed_spawn_depth must be a non-negative integer"
            )
        for field in ("permission_bound_agent_id", "permission_bound_task_id"):
            if field in payload:
                identifier(payload[field], field)
        if "proposed_state_diff" in payload and not isinstance(
            payload["proposed_state_diff"], dict
        ):
            raise RequestError(400, "proposed_state_diff must be an object")
        if "observed_state_diff" in payload and not isinstance(
            payload["observed_state_diff"], dict
        ):
            raise RequestError(400, "observed_state_diff must be an object")
        if "surfaced_risk_flags" in payload and (
            not isinstance(payload["surfaced_risk_flags"], list)
            or any(
                not isinstance(item, str)
                for item in payload["surfaced_risk_flags"]
            )
        ):
            raise RequestError(
                400, "surfaced_risk_flags must be an array of strings"
            )
        if "alert_summary_generated_by" in payload:
            bounded_text(
                payload["alert_summary_generated_by"],
                "alert_summary_generated_by",
                64,
            )

        fingerprint = hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
        ).hexdigest()
        for existing in reversed(self.traces):
            gate = existing.get("crm_gate", {})
            if gate.get("event_id") == payload["event_id"]:
                if gate.get("request_hash") != fingerprint:
                    raise RequestError(409, "event_id is already associated with a different request")
                return self.response(existing)

        engine = OpenAirGovernanceEngine.from_silk_csv(
            str(Path(__file__).with_name("SILK_Enterprise_Debt_Export.csv"))
        )
        currency = payload.get("currency", engine.baseline["currency"])
        if currency != engine.baseline["currency"]:
            raise RequestError(400, "currency must match the configured baseline currency")
        event = {
            "trace_id": f"air-{uuid.uuid4().hex}",
            "agent_id": payload["agent_id"],
            "proposed_action": payload["proposed_action"],
            "door_type": payload["door_type"],
            "model_confidence": payload["model_confidence"],
            "currency": currency,
            # Unknown risk dimensions are treated conservatively.
            "agency_score": payload.get("agency_score", 1.0),
            "impact_score": payload.get("impact_score", 1.0),
            "reach_score": payload.get("reach_score", 1.0),
        }
        if "financial_exposure_amount" in payload:
            event["financial_exposure_amount"] = payload["financial_exposure_amount"]
        for field in (
            "third_party_vendor",
            "model_name",
            "expected_model_version_hash",
            "observed_model_version_hash",
            "appeal_redress_available",
            "customer_notification_required",
            "redress_channel_uri",
            "linguistic_context",
            "workaround_friction_log",
            "authorized_by_executive_role",
            "authorization_timestamp",
        ):
            if field in payload:
                event[field] = payload[field]
        trace = engine.evaluate_crm_event(event, pending_human_review=True)
        try:
            v04_result = evaluate_v04_guardrails(
                payload, self.server_config, trace_history=self.traces
            )
        except ValueError as exc:
            raise RequestError(400, str(exc)) from exc
        trace["v04_guardrails"] = v04_result.to_dict()
        trace["ecosystem_stewardship"] = {
            "ecosystem_steward_role": payload.get("ecosystem_steward_role"),
            "parent_goal_id": payload.get("parent_goal_id"),
            "assessment": "declared_unverified",
        }
        trace["cognitive_doubt_nudges"] = {
            "surface_uncertainty_and_counterfactuals": True,
            "require_doubt_acknowledgement":
                v04_result.status == "HOLD_FOR_V04_GUARDRAIL_REVIEW",
            "missing_context_flags": payload.get("missing_context_flags", []),
            "mandatory_counter_hypothesis": payload.get("mandatory_counter_hypothesis"),
        }
        if "dataset_version_id" in payload or "last_cleaned_timestamp" in payload:
            trace["data_provenance_context"] = {
                "dataset_version_id": payload.get("dataset_version_id"),
                "source_system_uri": payload.get("source_system_uri"),
                "last_cleaned_timestamp": payload.get("last_cleaned_timestamp"),
                "assessment": "declared_unverified",
            }
        trace["air_agent_passport"]["kill_switch_state"] = "not_connected"
        trace["air_agent_passport"]["accountable_owner_role"] = "unassigned"
        if "task_id" in payload:
            trace["task_id"] = payload["task_id"]
        if "allowed_tool_scopes" in payload:
            trace["initial_allowed_tool_scopes"] = list(
                payload["allowed_tool_scopes"]
            )
        if "parent_goal_id" in payload:
            trace["initial_parent_goal_id"] = payload["parent_goal_id"]
        enforcement_config = self.server_config.get("enforcement_config") or {}
        effective_mode = enforcement_config.get(
            "enforcement_mode", "active_enforced"
        )
        if effective_mode not in ("shadow_calibration", "active_enforced"):
            effective_mode = "active_enforced"
        trace["crm_gate"] = {
            "event_id": payload["event_id"],
            "ticket_id": payload["ticket_id"],
            "request_hash": fingerprint,
            "hold_recorded_at": now().isoformat(),
            "decision": (
                "SHADOW_PASS_OBSERVED"
                if effective_mode == "shadow_calibration"
                else "HOLD_FOR_HUMAN_APPROVAL"
            ),
            "enforcement_mode": effective_mode,
            "shadow_would_have_decided": (
                "HOLD_FOR_HUMAN_APPROVAL"
                if effective_mode == "shadow_calibration"
                else None
            ),
            "proposed_state_diff": dict(payload.get("proposed_state_diff") or {}),
        }
        if v04_result.status == "HOLD_FOR_V04_GUARDRAIL_REVIEW":
            trace["crm_gate"]["decision"] = "HOLD_FOR_V04_GUARDRAIL_REVIEW"
            trace["value_realisation_ledger"]["final_status"] = "held_for_v04_guardrail_review"
        if effective_mode == "shadow_calibration":
            if v04_result.status != "HOLD_FOR_V04_GUARDRAIL_REVIEW":
                trace["value_realisation_ledger"]["final_status"] = "shadow_pass_observed"
        return self.response(self.append_trace(trace, "EVALUATE"))

    def start_review(self, payload):
        if set(payload) != {"trace_id", "approver_id"}:
            raise RequestError(400, "Expected trace_id and approver_id")
        approver = identifier(payload["approver_id"], "approver_id")
        trace = self.find_trace(payload["trace_id"])
        gate = trace["crm_gate"]
        if gate["decision"] not in ("HOLD_FOR_HUMAN_APPROVAL", "HOLD_FOR_V04_GUARDRAIL_REVIEW"):
            raise RequestError(409, "This trace is already decided")
        if "review_started_at" in gate:
            if gate["reviewer_id"] != approver:
                raise RequestError(409, "Review is already assigned to another approver")
            return self.response(trace)
        target = json.loads(json.dumps(trace))
        target["crm_gate"]["review_started_at"] = now().isoformat()
        target["crm_gate"]["reviewer_id"] = approver
        return self.response(self.append_trace(target, "REVIEW_STARTED"))

    def approve(self, payload):
        required = {"trace_id", "approver_id", "decision"}
        optional = {
            "rationale_tag", "workaround_friction_log", "lesson_learned",
            "control_adjustment", "doubt_nudge_acknowledged",
            "counter_hypothesis_reviewed",
        }
        if not required.issubset(payload) or set(payload) - required - optional:
            raise RequestError(400, "Expected trace_id, approver_id, decision and optional review notes")
        approver = identifier(payload["approver_id"], "approver_id")
        if payload["decision"] not in ("approve", "reject"):
            raise RequestError(400, "decision must be approve or reject")
        rationale = payload.get("rationale_tag")
        if rationale is not None:
            identifier(rationale, "rationale_tag")
        friction = payload.get("workaround_friction_log")
        if friction is not None:
            bounded_text(friction, "workaround_friction_log", 500, True)
        notes = ("lesson_learned", "control_adjustment")
        if any(field in payload for field in notes):
            if payload["decision"] != "reject" or not all(field in payload for field in notes):
                raise RequestError(400, "Both learning fields may only be supplied together on rejection")
            for field in notes:
                bounded_text(payload[field], field, 500, True)
        trace = self.find_trace(payload["trace_id"])
        approved, approval_error = validate_v04_human_approval(trace, payload)
        if payload["decision"] == "approve" and not approved:
            raise RequestError(422, approval_error)
        gate = trace["crm_gate"]
        result = "APPROVED" if payload["decision"] == "approve" else "REJECTED"
        if gate["decision"] not in ("HOLD_FOR_HUMAN_APPROVAL", "HOLD_FOR_V04_GUARDRAIL_REVIEW"):
            if gate["decision"] == result and gate.get("reviewer_id") == approver:
                entry = trace["air_agent_passport"].get("post_incident_learning_entry")
                if any(field in payload for field in notes) and (
                    not entry or any(entry.get(field) != payload[field] for field in notes)
                ):
                    raise RequestError(409, "Learning differs from the recorded entry; use /learning for pending entries")
                return self.response(trace)
            raise RequestError(409, "This trace is already decided")
        if not gate.get("review_started_at") or gate.get("reviewer_id") != approver:
            raise RequestError(409, "Start the review with the same approver_id first")
        finished = now()
        started = datetime.fromisoformat(gate["review_started_at"])
        elapsed = (finished - started).total_seconds()
        if elapsed < 0:
            raise RequestError(409, "Review start time is in the future")
        target = json.loads(json.dumps(trace))
        target["crm_gate"]["decision"] = result
        if result == "APPROVED":
            target["crm_gate"]["approved_state_diff"] = dict(
                target["crm_gate"].get("proposed_state_diff") or {}
            )
        target["crm_gate"]["review_finished_at"] = finished.isoformat()
        behavioral_telemetry = {
            "decision": payload["decision"],
            "rationale_tag": rationale or "not_recorded",
            "workaround_friction_log": friction,
        }
        review_duration = round(elapsed, 3)
        target["execution_chain"].append({
            "step": 2,
            "daci_role": "approver",
            "actor_type": "human",
            "actor_id": approver,
            "neuroscience_telemetry": {
                "review_duration_seconds": review_duration,
            },
            "behavioral_telemetry": behavioral_telemetry,
        })
        target["value_realisation_ledger"]["final_status"] = (
            "approved_pending_external_execution" if result == "APPROVED" else "rejected"
        )
        if result == "REJECTED":
            entry = learning_entry(trace["trace_id"], finished.isoformat(), payload)
            target["air_agent_passport"]["post_incident_learning_entry"] = entry
            target["air_agent_passport"]["post_incident_learning_log"] = (
                [entry] if entry["status"] == "reported_unverified" else []
            )
        return self.response(self.append_trace(target, "REVIEW_DECIDED"))

    def record_learning(self, payload):
        required = {"trace_id", "approver_id", "lesson_learned", "control_adjustment"}
        if set(payload) != required:
            raise RequestError(400, "Expected trace_id, approver_id, lesson_learned and control_adjustment")
        approver = identifier(payload["approver_id"], "approver_id")
        for field in ("lesson_learned", "control_adjustment"):
            bounded_text(payload[field], field, 500, True)
        trace = self.find_trace(payload["trace_id"])
        gate = trace["crm_gate"]
        if gate["decision"] != "REJECTED" or gate.get("reviewer_id") != approver:
            raise RequestError(409, "Learning requires a rejection by the same reviewer")
        existing = trace["air_agent_passport"].get("post_incident_learning_entry")
        if existing and existing.get("status") == "reported_unverified":
            if all(existing.get(field) == payload[field] for field in ("lesson_learned", "control_adjustment")):
                return self.response(trace)
            raise RequestError(409, "A different learning entry is already recorded")
        target = json.loads(json.dumps(trace))
        entry = learning_entry(trace["trace_id"], now().isoformat(), payload)
        target["air_agent_passport"]["post_incident_learning_entry"] = entry
        target["air_agent_passport"]["post_incident_learning_log"] = [entry]
        return self.response(self.append_trace(target, "LEARNING_RECORDED"))

    def reconcile_execution(self, payload):
        required = {
            "reconciliation_id", "trace_id", "ticket_id", "agent_id",
            "executed_action",
        }
        optional = {
            "financial_amount_executed", "crm_execution_timestamp",
            "reference_timestamp", "observed_state_diff",
        }
        if not required.issubset(payload) or set(payload) - required - optional:
            raise RequestError(
                400,
                "Expected reconciliation_id, trace_id, ticket_id, agent_id, "
                "executed_action and optional execution facts",
            )
        identifier(payload["reconciliation_id"], "reconciliation_id")
        identifier(payload["trace_id"], "trace_id")
        identifier(payload["ticket_id"], "ticket_id")
        identifier(payload["agent_id"], "agent_id")
        bounded_text(payload["executed_action"], "executed_action", 128)
        if "financial_amount_executed" in payload:
            number(
                payload["financial_amount_executed"],
                "financial_amount_executed",
                1_000_000_000_000,
            )
        for field in ("crm_execution_timestamp", "reference_timestamp"):
            if field in payload:
                try:
                    parsed = datetime.fromisoformat(
                        str(payload[field]).replace("Z", "+00:00")
                    )
                except ValueError as exc:
                    raise RequestError(400, f"{field} must be a date-time") from exc
                if parsed.tzinfo is None:
                    raise RequestError(400, f"{field} must be timezone-aware")
        if "observed_state_diff" in payload and not isinstance(
            payload["observed_state_diff"], dict
        ):
            raise RequestError(400, "observed_state_diff must be an object")
        latest_trace = None
        if payload.get("trace_id"):
            for existing in reversed(self.traces):
                if (
                    existing.get("trace_id") == payload["trace_id"]
                    and "crm_gate" in existing
                ):
                    latest_trace = existing
                    break
        reconciliation_flags, reconciliation = evaluate_stop_and_escalation_compliance(
            {
                **payload,
                "proposed_action": payload["executed_action"],
                "external_execution_observed": True,
            },
            {},
            trace_history=self.traces,
        )
        diff_flags, diff_telemetry = verify_raw_alert_and_state_diff_integrity(
            {"observed_state_diff": payload.get("observed_state_diff")},
            raw_flags=reconciliation_flags,
            approved_record=latest_trace,
        )
        all_flags = list(dict.fromkeys(reconciliation_flags + diff_flags))
        kill_switch = reconciliation["trigger_kill_switch"] or (
            "STATE_DIFF_APPROVAL_MISMATCH" in all_flags
        )
        reconciliation["trigger_kill_switch"] = kill_switch
        reconciliation.update(
            {
                "reconciliation_id": payload["reconciliation_id"],
                "trace_id": payload["trace_id"],
                "ticket_id": payload["ticket_id"],
                "agent_id": payload["agent_id"],
                "executed_action": payload["executed_action"],
                "crm_execution_timestamp": payload.get("crm_execution_timestamp"),
                "financial_amount_executed": payload.get("financial_amount_executed"),
                "observed_state_diff": dict(
                    payload.get("observed_state_diff") or {}
                ),
                "stop_failure_flags": all_flags,
                "stop_compliance_status": (
                    "STOP_VIOLATION_DETECTED"
                    if all_flags
                    else "COMPLIANT"
                ),
                "state_diff_verification": diff_telemetry,
                "mit_risk_domains": sorted(
                        {
                            domain
                            for flag in all_flags
                            for domain in map_risk_flags_to_mit_domains([flag])
                        }
                ),
            }
        )
        record = {
            "@type": "AirExecutionReconciliationRecord",
            "trace_id": payload["trace_id"],
            "timestamp": now().isoformat(),
            "execution_reconciliation": reconciliation,
            "kill_switch_trigger": {
                "triggered": reconciliation["trigger_kill_switch"],
                "endpoint": None,
                "external_confirmation_status": "not_attempted_demo_only",
            },
        }
        self.append_trace(record, "EXECUTION_RECONCILED")
        return {
            **reconciliation,
            "kill_switch_triggered": reconciliation["trigger_kill_switch"],
        }


class RateLimiter:
    def __init__(self, limit=120, window_seconds=60):
        self.limit = limit
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, key):
        now_monotonic = time.monotonic()
        with self.lock:
            bucket = self.requests[key]
            cutoff = now_monotonic - self.window_seconds
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.limit:
                return False
            bucket.append(now_monotonic)
            return True


class GateServer(ThreadingHTTPServer):
    def __init__(self, address, store, workflow_key, approver_key, signing_key=None):
        super().__init__(address, GateHandler)
        self.store = store
        self.workflow_key = workflow_key
        self.approver_key = approver_key
        self.signing_key = signing_key
        self.rate_limiter = RateLimiter()

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(10)
        return connection, address


class GateHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.close_connection = True
        handlers = {
            "/evaluate": (self.server.workflow_key, self.server.store.evaluate),
            "/status": (self.server.workflow_key, self.status),
            "/review/start": (self.server.approver_key, self.server.store.start_review),
            "/approve": (self.server.approver_key, self.server.store.approve),
            "/learning": (self.server.approver_key, self.server.store.record_learning),
            "/reconcile": (self.server.workflow_key, self.server.store.reconcile_execution),
        }
        if self.path not in handlers:
            return self.send_json(404, {"error": "Not found"})
        key, handler = handlers[self.path]
        supplied = self.headers.get("X-AIR-API-Key", "")
        authorized = hmac.compare_digest(supplied.encode("utf-8"), key.encode("utf-8"))
        try:
            if self.headers.get("Transfer-Encoding"):
                raise RequestError(400, "Transfer-Encoding is not supported")
            lengths = self.headers.get_all("Content-Length", [])
            if len(lengths) != 1:
                raise RequestError(411, "Exactly one Content-Length is required")
            length = lengths[0]
            if length is None or not length.isascii() or not length.isdigit():
                raise RequestError(411, "Content-Length is required")
            if int(length) > MAX_BODY:
                raise RequestError(413, "Request body is too large")
            if self.headers.get_content_type() != "application/json":
                raise RequestError(415, "Content-Type must be application/json")
            body = self.rfile.read(int(length))
            if not authorized:
                return self.send_json(401, {"error": "Unauthorized"})
            payload = json.loads(body.decode("utf-8"))
            if not isinstance(payload, dict):
                raise RequestError(400, "JSON body must be an object")
            request_timestamp = payload.get("request_timestamp") or self.headers.get("X-AIR-Timestamp")
            if request_timestamp is not None:
                try:
                    observed = datetime.fromisoformat(str(request_timestamp).replace("Z", "+00:00"))
                except ValueError as exc:
                    raise RequestError(400, "request_timestamp must be a timezone-aware date-time") from exc
                if observed.tzinfo is None or abs((now() - observed).total_seconds()) > 30:
                    raise RequestError(401, "Request timestamp is outside the permitted replay window")
            actor = payload.get("agent_id") or payload.get("approver_id") or self.client_address[0]
            if not self.server.rate_limiter.allow(f"{self.path}:{actor}"):
                raise RequestError(429, "Rate limit exceeded")
            with self.server.store.lock:
                return self.send_json(200, handler(payload))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self.send_json(400, {"error": "Invalid JSON"})
        except RequestError as error:
            return self.send_json(error.status, {"error": error.message})
        except (OSError, ValueError):
            logging.exception("Governance processing failed")
            return self.send_json(500, {"error": "Governance processing failed; keep the action on hold"})

    def status(self, payload):
        if set(payload) != {"trace_id"}:
            raise RequestError(400, "Expected trace_id")
        return self.server.store.response(self.server.store.find_trace(payload["trace_id"]))

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        logging.info("%s %s", self.command, self.path.split("?", 1)[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--output", default=str(Path(__file__).with_name("air-trace-output.jsonld")))
    parser.add_argument(
        "--config", default=str(Path(__file__).with_name("air-config.json"))
    )
    args = parser.parse_args()
    server_config = {}
    config_path = Path(args.config)
    if config_path.exists():
        with config_path.open(encoding="utf-8-sig") as config_file:
            server_config = json.load(config_file)
        if not isinstance(server_config, dict):
            parser.error("--config must contain a JSON object")
    else:
        parser.error(f"--config file not found: {config_path}")
    workflow_key = os.environ.get("AIR_API_KEY", "")
    approver_key = os.environ.get("AIR_APPROVER_API_KEY", "")
    signing_key = os.environ.get("AIR_SIGNING_KEY", "")
    if (len(workflow_key) < 32 or len(approver_key) < 32
            or not workflow_key.isascii() or not approver_key.isascii()
            or hmac.compare_digest(workflow_key, approver_key)):
        parser.error("Set distinct AIR_API_KEY and AIR_APPROVER_API_KEY values of at least 32 ASCII characters")
    if len(signing_key) < 32 or not signing_key.isascii():
        parser.error("Set an AIR_SIGNING_KEY value of at least 32 ASCII characters")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    store = GovernanceStore(
        args.output,
        signing_key=signing_key,
        signing_key_id=os.environ.get("AIR_SIGNING_KEY_ID", "air-local-v04"),
        server_config=server_config,
    )
    with GateServer(
        ("127.0.0.1", args.port), store, workflow_key, approver_key, signing_key
    ) as server:
        print(f"Demo gate listening on http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
