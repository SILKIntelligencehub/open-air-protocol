#!/usr/bin/env python3
"""Generate the Open A.I.R. v0.1 executive full-lifecycle PDF report."""

import argparse
import hashlib
import hmac
import json
import math
import statistics
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


NAVY = colors.HexColor("#0B1F35")
GOLD = colors.HexColor("#D9A441")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
LIGHT = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
GREEN = colors.HexColor("#166534")
AMBER = colors.HexColor("#92400E")
RED = colors.HexColor("#991B1B")


def number(value: Any) -> Optional[float]:
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None


def percent(value: Optional[float]) -> str:
    return "Not recorded" if value is None else f"{value * 100:.1f}%"


def score(value: Optional[float]) -> str:
    return "Not recorded" if value is None else f"{value:.3f}"


def load_traces(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        fallback = path.with_name("air-trace-sample-output.jsonld")
        if fallback.exists():
            path = fallback
        else:
            raise FileNotFoundError(f"Trace file not found: {path}")
    with path.open(encoding="utf-8-sig") as source:
        data = json.load(source)
    records = data if isinstance(data, list) else [data]
    if not records or not all(isinstance(record, dict) for record in records):
        raise ValueError("Trace input must contain one or more JSON objects")
    return records


def latest_states(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    latest: Dict[str, Dict[str, Any]] = {}
    for index, record in enumerate(records):
        trace_id = str(record.get("trace_id") or f"record-{index}")
        current = latest.get(trace_id)
        provenance = record.get("cryptographic_provenance") or {}
        current_sequence = (current or {}).get("cryptographic_provenance", {}).get(
            "sequence_number", -1
        )
        sequence = provenance.get("sequence_number", -1)
        if current is None or sequence >= current_sequence or sequence == -1:
            latest[trace_id] = record
    return list(latest.values())


def verify_hash_links(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    genesis = "sha256:" + "0" * 64
    expected = genesis
    verified = 0
    signed = 0
    legacy = 0
    sequence = 0
    failures: List[str] = []
    for record in records:
        provenance = record.get("cryptographic_provenance")
        if not provenance:
            legacy += 1
            continue
        sequence += 1
        if provenance.get("sequence_number") != sequence:
            failures.append(f"Sequence mismatch at #{provenance.get('sequence_number')}.")
            break
        if provenance.get("previous_trace_hash") != expected:
            failures.append(f"Previous-hash mismatch at sequence #{sequence}.")
            break
        unsigned = {
            key: value
            for key, value in record.items()
            if key != "cryptographic_provenance"
        }
        payload = json.dumps(
            unsigned, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        expected_hash = "sha256:" + hashlib.sha256(payload).hexdigest()
        if not hmac.compare_digest(
            str(provenance.get("payload_hash", "")), expected_hash
        ):
            failures.append(f"Payload-hash mismatch at sequence #{sequence}.")
            break
        verified += 1
        if provenance.get("record_signature"):
            signed += 1
        expected = expected_hash
    return {
        "verified_links": verified,
        "signed_records": signed,
        "legacy_records": legacy,
        "status": (
            "Hash chain failed"
            if failures
            else "Hash links verified"
            if verified
            else "Legacy unsigned trace"
        ),
        "failures": failures,
    }


def compute_metrics(all_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    records = latest_states(all_records)
    total = len(records)
    org_name = "Organisation not recorded"
    currency = "Not recorded"
    debt_scores: List[float] = []
    readiness_records = 0
    readiness_passes = 0
    data_scores: List[float] = []
    human_readiness: List[float] = []
    autonomous = approved = rejected = pending = shadow = shadow_holds = 0
    review_durations: List[float] = []
    short_reviews = streak_alerts = 0
    grounding_scores: List[float] = []
    doubt_reviews = 0
    v04_guardrail_holds = 0
    mit_domains: Counter[str] = Counter()
    risk_flags: List[str] = []
    pcr_minutes = leakage = rework_minutes = 0.0
    hourly_costs: List[float] = []
    agent_totals = idle_totals = chatter_messages = substantive_messages = 0
    event_counts: Counter[str] = Counter()
    zero_value_hops = 0
    sub_agents = 0
    permission_ratios: List[float] = []
    shadow_ai_inventory = "Not recorded"
    fallback_covered = 0
    fallback_records = 0
    source_grounded = 0
    grounded_total = 0
    coverage_verified: Counter[str] = Counter()
    coverage_declared: Counter[str] = Counter()
    coverage_missing: Counter[str] = Counter()
    vortex_widened = 0
    vortex_triggers: Counter[str] = Counter()
    stop_bypasses = 0
    handoff_failures = 0
    reconciliation_records = 0
    dataset_versions = set()
    last_cleaned = set()

    for record in records:
        reconciliation = record.get("execution_reconciliation")
        if reconciliation:
            reconciliation_records += 1
            stop_flags = reconciliation.get("stop_failure_flags") or []
            if "CRITICAL_STOP_BYPASS_DETECTED" in stop_flags:
                stop_bypasses += 1
            if (
                "MANDATORY_HANDOFF_IGNORED" in stop_flags
                or "ACTIVE_HOLD_TICKET_REENTRY_BLOCKED" in stop_flags
            ):
                handoff_failures += 1
            risk_flags.extend(stop_flags)
            mit_domains.update(reconciliation.get("mit_risk_domains") or [])
            continue
        org = record.get("organization_context") or {}
        if org.get("org_id"):
            org_name = str(org["org_id"])
        baseline = record.get("silk_diagnostic_baseline") or {}
        debt = number(baseline.get("ai_enterprise_debt_score"))
        if debt is not None:
            debt_scores.append(debt)
        readiness = number(baseline.get("human_readiness_index"))
        if readiness is not None:
            human_readiness.append(readiness)

        pre = record.get("pre_deployment_readiness_gate") or {}
        if pre:
            readiness_records += 1
            if pre.get("gate_status") == "GO_APPROVED_FOR_DEPLOYMENT":
                readiness_passes += 1
            audit = pre.get("data_readiness_audit") or {}
            data_score = number(audit.get("data_completeness_score"))
            if data_score is not None:
                data_scores.append(data_score)
            if audit.get("dataset_version_id"):
                dataset_versions.add(str(audit["dataset_version_id"]))
            if audit.get("last_cleaned_timestamp"):
                last_cleaned.add(str(audit["last_cleaned_timestamp"]))
            inventory = pre.get("shadow_ai_and_vendor_inventory") or {}
            if inventory:
                shadow_ai_inventory = (
                    "Declared verified"
                    if inventory.get("shadow_ai_and_vendor_inventory_verified") is True
                    else "Not verified"
                )
            if "manual_fallback_continuity_verified" in pre:
                fallback_records += 1
                if pre.get("manual_fallback_continuity_verified") is True:
                    fallback_covered += 1

        ledger = record.get("value_realisation_ledger") or {}
        if ledger.get("currency"):
            currency = str(ledger["currency"])
        pcr_minutes += number(ledger.get("pcr_opportunity_minutes_saved")) or 0
        leakage += number(
            ledger.get("value_leakage_prevented")
            or ledger.get("value_leakage_prevented_zar")
        ) or 0
        rework_minutes += number(ledger.get("rework_ai_debt_minutes")) or 0
        hourly = number(ledger.get("hourly_fully_loaded_cost"))
        if hourly is not None:
            hourly_costs.append(hourly)

        gate = record.get("crm_gate") or {}
        decision = str(gate.get("decision", ""))
        status = str(ledger.get("final_status", ""))
        mode = gate.get("enforcement_mode")
        if mode == "shadow_calibration":
            shadow += 1
            if gate.get("shadow_would_have_decided") == "HOLD_FOR_HUMAN_APPROVAL":
                shadow_holds += 1
        if decision == "SHADOW_PASS_OBSERVED" or status == "shadow_pass_observed":
            pass
        elif status == "executed_autonomously":
            autonomous += 1
        elif decision == "APPROVED" or status in {
            "approved_with_human_oversight",
            "approved_pending_external_execution",
        }:
            approved += 1
        elif decision == "REJECTED" or status in {
            "blocked_by_human_catch",
            "rejected",
        }:
            rejected += 1
        elif "HOLD" in decision or "pending" in status:
            pending += 1

        for step in record.get("execution_chain") or []:
            neuro = step.get("neuroscience_telemetry") or {}
            duration = number(
                neuro.get("review_duration_seconds")
                or neuro.get("review_elapsed_seconds")
            )
            if duration is not None:
                review_durations.append(duration)
            if neuro.get("rubber_stamp_detected") is True:
                short_reviews += 1
            if neuro.get("vigilance_decrement_alert") is True:
                streak_alerts += 1

        guardrails = record.get("v04_guardrails") or {}
        if guardrails.get("status") == "HOLD_FOR_V04_GUARDRAIL_REVIEW":
            v04_guardrail_holds += 1
        risk_flags.extend(guardrails.get("risk_flags") or [])
        mit_domains.update(
            guardrails.get("mit_risk_domains")
            or guardrails.get("mit_risk_domain_ids")
            or []
        )
        evidence = guardrails.get("evidence_coverage_summary") or {}
        coverage_verified.update(evidence.get("verified_controls") or [])
        coverage_declared.update(evidence.get("declared_unverified_controls") or [])
        coverage_missing.update(evidence.get("missing_evidence_fields") or [])
        vortex = guardrails.get("vortex_oversight_state") or {}
        if vortex.get("vortex_widened") is True:
            vortex_widened += 1
        vortex_triggers.update(vortex.get("widening_triggers_fired") or [])
        provenance = guardrails.get("provenance_and_citation_check") or {}
        grounding = number(provenance.get("grounding_score"))
        if grounding is not None:
            grounded_total += 1
            grounding_scores.append(grounding)
            if provenance.get("source_verification_status") == "verified_against_primary_text":
                source_grounded += 1
        resolution = record.get("human_oversight_resolution") or {}
        if resolution.get("doubt_nudge_acknowledged") is True:
            doubt_reviews += 1

        fleet = record.get("multi_agent_orchestration") or {}
        roles = fleet.get("role_counts") or {}
        agent_totals += int(number(roles.get("total_agents")) or 0)
        idle_totals += int(number(fleet.get("idle_agents")) or 0)
        metrics = fleet.get("work_quality_metrics") or {}
        ratio = number(metrics.get("permission_to_output_ratio"))
        if ratio is not None:
            permission_ratios.append(ratio)
        zero_value_hops += int(
            number(metrics.get("zero_value_passthrough_hops")) or 0
        )
        sub_agents += int(number(metrics.get("sub_agents_spawned")) or 0)
        for event, count in (fleet.get("event_counts") or {}).items():
            value = number(count)
            if value is not None and value >= 0:
                event_counts[str(event)] += int(value)
                if "substantive" in str(event).lower() or "handoff" in str(event).lower():
                    substantive_messages += int(value)
                if "ceremonial" in str(event).lower() or "thank" in str(event).lower():
                    chatter_messages += int(value)

    hourly = statistics.mean(hourly_costs) if hourly_costs else None
    productivity_value = (pcr_minutes / 60) * hourly if hourly is not None else None
    rework_cost = (rework_minutes / 60) * hourly if hourly is not None else None
    net_value = (
        productivity_value + leakage - rework_cost
        if productivity_value is not None and rework_cost is not None
        else None
    )
    chain = verify_hash_links(all_records)
    debt_average = statistics.mean(debt_scores) if debt_scores else None
    data_average = statistics.mean(data_scores) if data_scores else None
    readiness_rate = readiness_passes / readiness_records if readiness_records else None
    catch_rate = rejected / total if total else None
    reviews = len(review_durations)
    review_integrity = (
        (reviews - short_reviews) / reviews if reviews else None
    )
    containment_events = autonomous + approved + rejected + pending
    containment_block_rate = rejected / containment_events if containment_events else None
    outcome_efficiency = (
        (autonomous + approved) / total if total else None
    )

    return {
        "records": total,
        "ledger_records": len(all_records),
        "organisation": org_name,
        "currency": currency,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "readiness_rate": readiness_rate,
        "readiness_records": readiness_records,
        "data_completeness": data_average,
        "ai_debt": debt_average,
        "human_readiness": statistics.mean(human_readiness) if human_readiness else None,
        "fallback_rate": fallback_covered / fallback_records if fallback_records else None,
        "dataset_versions": sorted(dataset_versions) or ["Not recorded"],
        "last_cleaned": sorted(last_cleaned)[-1] if last_cleaned else "Not recorded",
        "shadow_ai_inventory": shadow_ai_inventory,
        "autonomous": autonomous,
        "approved": approved,
        "rejected": rejected,
        "pending": pending,
        "shadow": shadow,
        "shadow_holds": shadow_holds,
        "catch_rate": catch_rate,
        "containment_block_rate": containment_block_rate,
        "median_review": statistics.median(review_durations) if review_durations else None,
        "review_integrity": review_integrity,
        "short_reviews": short_reviews,
        "streak_alerts": streak_alerts,
        "grounding_rate": source_grounded / grounded_total if grounded_total else None,
        "average_grounding": statistics.mean(grounding_scores) if grounding_scores else None,
        "doubt_reviews": doubt_reviews,
        "v04_guardrail_holds": v04_guardrail_holds,
        "permission_ratio": statistics.mean(permission_ratios) if permission_ratios else None,
        "agents": agent_totals,
        "idle_agents": idle_totals,
        "zero_value_hops": zero_value_hops,
        "sub_agents": sub_agents,
        "event_counts": dict(event_counts),
        "stop_bypasses": stop_bypasses,
        "handoff_failures": handoff_failures,
        "reconciliation_records": reconciliation_records,
        "mit_domains": dict(mit_domains),
        "vortex_widened": vortex_widened,
        "vortex_triggers": dict(vortex_triggers),
        "evidence_coverage_summary": {
            "verified_controls": sorted(coverage_verified),
            "declared_unverified_controls": sorted(coverage_declared),
            "missing_evidence_fields": sorted(coverage_missing),
        },
        "chatter_messages": chatter_messages,
        "substantive_messages": substantive_messages,
        "pcr_minutes": pcr_minutes,
        "leakage": leakage,
        "rework_minutes": rework_minutes,
        "rework_cost": rework_cost,
        "net_value": net_value,
        "outcome_efficiency": outcome_efficiency,
        "chain": chain,
        "risk_flags": list(dict.fromkeys(risk_flags)),
    }


def build_pdf(metrics: Dict[str, Any], output: Path) -> Path:
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "Title", parent=styles["Heading1"], fontSize=18, leading=21, textColor=colors.white
    )
    subtitle = ParagraphStyle(
        "Subtitle", parent=styles["Normal"], fontSize=9, leading=12, textColor=colors.white
    )
    h2 = ParagraphStyle(
        "H2", parent=styles["Heading2"], fontSize=11, leading=14, textColor=NAVY, spaceBefore=7, spaceAfter=4
    )
    body = ParagraphStyle(
        "Body", parent=styles["Normal"], fontSize=8, leading=10.5, textColor=SLATE
    )
    small = ParagraphStyle(
        "Small", parent=body, fontSize=7.2, leading=9, textColor=MUTED
    )
    header = ParagraphStyle(
        "Header", parent=body, fontName="Helvetica-Bold", textColor=colors.white
    )
    kpi = ParagraphStyle(
        "KPI", parent=body, fontName="Helvetica-Bold", fontSize=13, alignment=TA_CENTER, textColor=NAVY
    )
    klabel = ParagraphStyle(
        "KLabel", parent=small, alignment=TA_CENTER, textColor=MUTED
    )

    doc = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        leftMargin=13 * mm,
        rightMargin=13 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
    )
    story = []
    banner = Table(
        [
            [Paragraph("_S.I.L.K A.I.R. Full-Lifecycle Governance, Debt &amp; Value Scorecard", title)],
            [Paragraph(
                f"Open A.I.R. v0.1 - {metrics['organisation']} - Generated {metrics['generated_at']}",
                subtitle,
            )],
        ],
        colWidths=[184 * mm],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 3, GOLD),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.extend([banner, Spacer(1, 4 * mm)])

    def display(value: Any, suffix: str = "") -> str:
        if value is None:
            return "Not recorded"
        if isinstance(value, float):
            return f"{value:.1f}{suffix}"
        return f"{value}{suffix}"

    headline = [
        ("Stage-0 pass rate", percent(metrics["readiness_rate"])),
        ("AI enterprise debt", score(metrics["ai_debt"])),
        ("Net value realised", "Not recorded" if metrics["net_value"] is None else f"{metrics['currency']} {metrics['net_value']:,.2f}"),
        ("Human catch rate", percent(metrics["catch_rate"])),
        ("Containment block rate", percent(metrics["containment_block_rate"])),
    ]
    cards = Table(
        [
            [Paragraph(label, klabel) for label, _ in headline],
            [Paragraph(value, kpi) for _, value in headline],
        ],
        colWidths=[36.8 * mm] * 5,
    )
    cards.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(cards)

    story.append(Paragraph("1. Pre-Deployment Readiness & Organisational AI Debt", h2))
    story.append(Paragraph(
        "Plain-English reading: this section answers whether the organisation has a clear problem, sufficiently trustworthy data, explicit human recourse, inventoried vendor/shadow AI, and a tested non-AI fallback before deployment.",
        body,
    ))
    readiness_rows = [
        ["Executive question", "Recorded evidence", ],
        ["Is data ready?", percent(metrics["data_completeness"]), f"Dataset: {', '.join(metrics['dataset_versions'])}; last cleaned: {metrics['last_cleaned']}"],
        ["Is organizational debt controlled?", score(metrics["ai_debt"]), "Higher values indicate more readiness debt and should trigger stronger remediation."],
        ["Can people safely sustain oversight?", score(metrics["human_readiness"]), "Supports - but does not prove - organizational readiness for sustained human review."],
        ["Is Shadow AI inventoried?", metrics["shadow_ai_inventory"], "A declared inventory check; it does not independently discover tools."],
        ["Is a manual fallback covered?", percent(metrics["fallback_rate"]), "Only records where continuity evidence is present in the loaded trace."],
        ["Are Stage-0 gates passing?", percent(metrics["readiness_rate"]), f"{metrics['readiness_records']} readiness record(s) included."],
    ]
    story.append(make_table(readiness_rows, [48 * mm, 48 * mm, 88 * mm], header, body))

    story.append(Paragraph("2. Three-Science Human & System Oversight", h2))
    oversight_rows = [
        ["Science / control", "Key metric", "Executive interpretation"],
        ["Decision Science", f"Auto {metrics['autonomous']} - Approved {metrics['approved']} - Rejected {metrics['rejected']} - Pending {metrics['pending']}", "Shows where decisions were autonomous, supervised, blocked or still awaiting review."],
        ["Neuroscience telemetry", f"Median review {display(metrics['median_review'], 's')} - integrity {percent(metrics['review_integrity'])}", f"{metrics['short_reviews']} short-review flags and {metrics['streak_alerts']} streak alerts; not clinical findings."],
        ["Behavioural Science", f"Grounding {percent(metrics['grounding_rate'])} - doubt reviews {metrics['doubt_reviews']}", "Shows source-grounding and counter-hypothesis evidence, not reviewer competence."],
        ["Agent/work quality", f"Agents {metrics['agents']} - idle {metrics['idle_agents']} - zero-value hops {metrics['zero_value_hops']} - sub-agents {metrics['sub_agents']}", "Highlights bot bloat, coordination friction and possible process inflation."],
        ["Supervisor independence", f"Mean permission ratio {display(metrics['permission_ratio'])}", "A high ratio can indicate permission loops; it does not prove malicious behavior."],
    ]
    story.append(make_table(oversight_rows, [45 * mm, 57 * mm, 82 * mm], header, body))
    story.append(PageBreak())

    story.append(Paragraph("3. AI Value Realisation & Business Impact", h2))
    story.append(Paragraph(
        "The report separates recorded financial effects from operational volume. Missing CRM outcome fields are shown as not recorded rather than converted into assumed savings.",
        body,
    ))
    value_rows = [
        ["Metric", "Recorded result", "What it means"],
        ["Productive capacity released", f"{metrics['pcr_minutes']:.1f} minutes", "Reported manual time opportunity released; downstream realization must be independently confirmed."],
        ["Prevented exposure / leakage", f"{metrics['currency']} {metrics['leakage']:,.2f}", "Exposure associated with recorded human catches; it is not proof of avoided loss."],
        ["Review rework", f"{metrics['rework_minutes']:.1f} minutes", "Recorded effort spent correcting or validating AI output."],
        ["Net recorded AI value", "Not recorded" if metrics["net_value"] is None else f"{metrics['currency']} {metrics['net_value']:,.2f}", "Productivity value plus recorded prevented exposure less rework cost."],
        ["Outcome efficiency", percent(metrics["outcome_efficiency"]), "Completed/approved records divided by all latest trace states; not a customer-outcome KPI without CRM confirmation."],
    ]
    story.append(make_table(value_rows, [48 * mm, 46 * mm, 90 * mm], header, body))

    story.append(Paragraph("4. v0.1 Provenance, Shadow Mode & Containment", h2))
    chain = metrics["chain"]
    controls_rows = [
        ["Control", "Status / evidence", "Executive reading"],
        ["Hash-chain integrity", f"{chain['status']} - {chain['verified_links']} verified, {chain['legacy_records']} legacy", "Browser/server hash checks detect many edits; HMAC validation and independent anchoring still require trusted infrastructure."],
        ["Signed transitions", f"{chain['signed_records']} records contain signatures", "A signature being present is not the same as browser-verified cryptographic proof."],
        ["Shadow calibration", f"{metrics['shadow']} shadow events; {metrics['shadow_holds']} would have held; {metrics['vortex_widened']} vortex re-open(s)", "Supports threshold observation without treating a shadow result as execution permission."],
        ["v0.1 guardrail holds", str(metrics["v04_guardrail_holds"]), "Includes toxic/policy, source, supervisor, infrastructure, memory and other deterministic policy holds."],
        ["Stop bypasses", str(metrics["stop_bypasses"]), "Reported downstream executions without a matching approved signed trace; external enforcement remains to be confirmed."],
        ["Ignored handoff / ticket re-entry", str(metrics["handoff_failures"]), "Agent attempts that conflicted with mandatory handoff or an active human hold."],
        ["Execution reconciliations", str(metrics["reconciliation_records"]), "Post-action comparison records received from CRM or automation audit feeds."],
        ["Temporary permissions and task boundaries", "Recorded only when supplied", "Expired TTL and off-scope tool checks require the relevant runtime fields."],
        ["Language and workslop controls", f"Substantive/handoff events {metrics['substantive_messages']} - ceremonial events {metrics['chatter_messages']}", "High internal volume is not external value."],
        ["MIT AI Risk Repository cross-walk", ", ".join(sorted(metrics["mit_domains"])) or "No domain mapped", "Informative taxonomy alignment (Slattery et al., CC BY 4.0); not conformance or certification."],
    ]
    story.append(make_table(controls_rows, [48 * mm, 55 * mm, 81 * mm], header, body))

    story.append(Paragraph("5. Active Risk Register & Management Priorities", h2))
    risks = list(dict.fromkeys(metrics["risk_flags"] + chain["failures"]))
    risk_rows = [["Severity", "Detected or missing control", "Recommended management action"]]
    if not risks:
        risk_rows.append(["Information", "No v0.1 risk flags in the selected traces", "Continue monitoring; absence of flags does not prove absence of risk."])
    for flag in risks[:12]:
        severity = "High" if any(term in flag for term in ("TAMPER", "EXPIRED", "TOXIC", "UNVERIFIED", "INFRA", "MISMATCH")) else "Medium"
        action = {
            "RISK_UNVERIFIED_OR_UNGROUNDED_CLAIM": "Require a primary-source citation and re-review before approval.",
            "SUPERVISOR_EVIDENCE_NOT_INDEPENDENT": "Use an external deterministic source or independent human reviewer.",
            "RISK_EPHEMERAL_PERMISSION_EXPIRED": "Issue a fresh task-scoped permission or block the request.",
            "GOAL_TO_ACTION_ALIGNMENT_FAILED": "Confirm the parent goal and authorized outcome registry.",
        }.get(flag, "Investigate the trace, record the control adjustment and assign an accountable owner.")
        risk_rows.append([severity, flag, action])
    story.append(make_table(risk_rows, [24 * mm, 76 * mm, 84 * mm], header, body))
    story.append(Paragraph("Evidence Coverage Disclosure", h2))
    evidence = metrics["evidence_coverage_summary"]
    evidence_rows = [
        ["Evidence class", "Coverage recorded", "Executive interpretation"],
        ["Deterministically verified", ", ".join(evidence["verified_controls"]) or "None recorded", "Gateway-enforced checks or primary-text hash evidence."],
        ["Declared, not independently verified", ", ".join(evidence["declared_unverified_controls"]) or "None recorded", "Organizational assertions and metadata require external validation."],
        ["Missing evidence", ", ".join(evidence["missing_evidence_fields"]) or "None missing", "Absence of evidence should not be treated as a passing control."],
    ]
    story.append(make_table(evidence_rows, [44 * mm, 72 * mm, 68 * mm], header, body))

    story.extend([
        Spacer(1, 3 * mm),
        Paragraph(
            "<b>Executive qualification:</b> This report summarizes records and declarations captured by Open A.I.R. v0.1. "
            "It does not independently prove legal compliance, correct model reasoning, avoided loss, downstream CRM execution, "
            "clinical safety, employee performance, or tamper resistance against an operator who controls both the ledger and signing key.",
            small,
        ),
    ])
    doc.build(story)
    return output


def make_table(
    rows: List[List[str]],
    widths: List[float],
    header_style: ParagraphStyle,
    body_style: ParagraphStyle,
) -> Table:
    formatted = []
    for row_index, row in enumerate(rows):
        formatted.append([
            cell if isinstance(cell, Paragraph) else Paragraph(
                str(cell), header_style if row_index == 0 else body_style
            )
            for cell in row
        ])
    table = Table(formatted, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        default=str(Path(__file__).with_name("air-trace-output.jsonld")),
        help="JSON-LD trace input (falls back to air-trace-sample-output.jsonld).",
    )
    parser.add_argument(
        "--output",
        default=str(Path(__file__).with_name("Open_AIR_v01_Full_Lifecycle_Performance_Report.pdf")),
        help="Output PDF path.",
    )
    args = parser.parse_args()
    records = load_traces(Path(args.input))
    metrics = compute_metrics(records)
    output = build_pdf(metrics, Path(args.output))
    print(
        f"Generated {output} from {len(records)} ledger records "
        f"({metrics['records']} latest decision states)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

