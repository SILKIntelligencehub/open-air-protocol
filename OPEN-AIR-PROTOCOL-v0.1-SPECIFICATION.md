# The Open A.I.R. Protocol (v0.1) — Complete Specification
**_S.I.L.K A.I.R.™ Governance & Adoption Intelligence Suite**

*Authored by S.I.L.K Intelligence | Released Dec 2026 | Aligned to Unit of Governance, Bezos Decision Architecture, DACI, Neuro-Behavioral Science, Regulatory Compliance (ZA POPIA, EU AI Act, ISO-IEC 42001)*

---

## Executive Summary

The Open A.I.R. Protocol (v0.1) is a machine-executable standard for governing AI autonomy in high-stakes workflows, bridging three interoperable layers:

1. **Static AI Adoption Baseline** (`silk_diagnostic_baseline.json`) — Ingested from _S.I.L.K A.I.R.™ Executive Adoption, Human Readiness, and Enterprise Debt/Transformation assessments, dynamically recalibrating autonomy gates.
2. **Machine-Readable Policy** (`air-policy.schema.json`) — JSON Schema defining Units of Governance (AIR), Decision Science (Bezos Doors + DACI), regulatory boundaries, and neuroscience guardrails.
3. **Tamper-Evident Provenance** (`air-trace.jsonld`) — Living Governance Records ("Agent Passports") capturing every AI decision, human intervention, review latency, and value realization in linked-data format for POPIA Sec. 71 and EU AI Act Art. 14 compliance.

---

## Part 1: Architecture & Principles

### 1.1 The Three _S.I.L.K A.I.R.™ Diagnostic Engines

| Assessment | Purpose | Outputs | Recalibration Trigger |
|:---|:---|:---|:---|
| **Executive AI Adoption** | Organizational readiness & strategic alignment | Decision Debt™, Governance Debt™ | Quarterly executive workshop |
| **Human Readiness Index™** | Cognitive load, fatigue, skill preservation | HRI (0.0–1.0), override patterns | Real-time override rate spike |
| **Enterprise AI Debt Score™** | Technical & governance anti-patterns | AEDS™, Debt Classification™, Value Realisation Debt™ | Rolling 30-day assessment |

### 1.2 Dynamic Confidence Gate Formula

The Open A.I.R. Protocol automatically tightens the AI autonomy threshold based on organizational debt profiles:

```
Adjusted Confidence Gate = Base (0.80)
  + (Decision Debt™ Ã— 0.15)
  + (Governance Debt™ Ã— 0.10)
  + (1.0 âˆ’ Human Readiness Index™) Ã— 0.05

Example: If Decision Debt = 0.70, Governance Debt = 0.69, HRI = 0.62:
  â†’ 0.80 + 0.105 + 0.069 + 0.019 = 0.993 (99.3% required confidence before autonomy)
```

**Principle:** High organizational debt automatically forces human-in-the-loop for all but trivial AI decisions.

### 1.3 Unit of Governance (UoG) & Risk Tiering

Each AI agent and workflow is decomposed into smallest governable unit (Unit of Governance). Each UoG has:

- **Accountability Boundary** (kill-switch authority, permitted tools, delegation rules)
- **Risk Tiering** (Agency, Impact, Reach scored 0.0–1.0, adjusted by organizational debt)
- **Decision Science** (Bezos Door classification, DACI matrix, autonomy mode)
- **Continuous Reassessment** (auto-downgrade if override rate or rubber-stamping spikes)

```
AIR Risk Score = (Agency + Impact + Reach) / 3.0
Debt-Adjusted AIR Risk = AIR Risk Score Ã— (1.0 + (Agentic AI Debt Ã— 0.25) + (Governance Debt Ã— 0.15))

TIER_1_LOW_RISK_AUTONOMOUS:  AIR Risk â‰¤ 0.40
TIER_2_MODERATE_RISK_SUPERVISED: 0.40 < AIR Risk â‰¤ 0.70
TIER_3_HIGH_RISK_AGENTIC: AIR Risk > 0.70 (mandatory human review)
```

### 1.4 Bezos One-Way / Two-Way Door Framework

| Door Type | Reversibility | Autonomy | DACI Role | Escalation |
|:---|:---|:---|:---|:---|
| **Two-Way Door** | Fully reversible | AI can execute if confidence â‰¥ gate & no other flags | Driver (AI) only | Escalates to Approver if financial/legal risk |
| **One-Way Door** | Irreversible (financial, legal, personal impact) | Mandatory human Approver signature | Driver (AI) â†’ Approver (Human) | Kill-switch, unauthorized tool, downgrade, or override rationale required |

### 1.5 DACI Decision Rights

Every decision chain logs:

- **Driver** (usually the AI agent proposing action)
- **Approver** (humans with veto authority for high-risk doors)
- **Contributors** (optional advisors pulled in via escalation rules)
- **Informed** (stakeholders notified post-decision for audit trail)

---

## Part 2: `air-policy.schema.json` — The Permission Slip

The JSON Schema machine-readable governance policy. Key sections:

### 2.1 Organization Context
```json
{
  "org_id": "Test AI",
  "industry": "BPO | Financial Services | Public Sector",
  "geography": "South Africa | EU | UK | US",
  "tech_stack": {
    "crm_platform": "Salesforce | Zendesk | HubSpot",
    "contact_centre_platform": "NICE CXone | Genesys",
    "ai_platforms": ["Anthropic Claude", "OpenAI GPT", "Salesforce Einstein"]
  }
}
```

### 2.2 SILK Diagnostic Baseline (Auto-Populated)
```json
{
  "human_readiness_index": 0.619,  // From Human Readiness™ assessment
  "ai_enterprise_debt_score": 0.732,  // From Enterprise Debt™ assessment
  "debt_classification": "Severe Enterprise Debt",  // Auto-triggered escalation
  "decision_debt": 0.700,  // Strategic/structural gaps
  "governance_debt": 0.688,  // Control & oversight gaps
  "agentic_ai_debt": 0.583,  // AI-specific autonomy risks
  "value_realisation_debt": 0.844  // Measured ROI risk
}
```

### 2.3 Regulatory Compliance Checklist
```json
{
  "active_frameworks": [
    "AIR-UNIT-OF-GOVERNANCE-2026",
    "ZA-POPIA",
    "EU-AI-ACT",
    "ISO-IEC-42001"
  ],
  "popia_sec71_automated_decision_safeguard": true,
  "popia_sec72_cross_border_check": true,
  "eu_ai_act_risk_tier": "high_risk_art14_oversight"
}
```

### 2.4 Units of Governance (Array)
Each UoG defines one AI agent + workflow boundary:

```json
{
  "uog_id": "uog-za-triage-01",
  "task_id": "auto_categorize_billing_inquiry",
  "air_accountability_boundary": {
    "accountable_owner_role": "BPO_Operations_Lead",
    "permitted_tools": ["crm_read_only", "faq_responder"],
    "sub_agent_delegation_allowed": false,
    "kill_switch_state": "active",  // Can be "paused_for_review" or "revoked"
    "kill_switch_endpoint": "https://governance-api.example.com/kill-switch/uog-za-triage-01"
  },
  "air_risk_tiering": {
    "agency_score": 0.25,  // AI autonomy degree
    "impact_score": 0.15,  // Customer/business impact
    "reach_score": 0.20    // How many transactions affected
  },
  "decision_science": {
    "door_type": "two_way_door",
    "autonomy_mode": "autonomous_execute",  // vs "human_in_the_loop" or "human_only_skill_reserve"
    "confidence_threshold": 0.80,
    "daci": {
      "driver": "salesforce_einstein_triage",
      "approver": "bpo_operations_lead",
      "contributors": [],
      "informed": ["compliance_team@company.com"]
    }
  },
  "neuroscience_guardrails": {
    "min_human_review_seconds": 12,  // Rubber-stamp threshold
    "max_consecutive_reviews": 15,  // Vigilance fatigue threshold
    "junior_skill_preservation_ratio": 0.25  // Minimum % of decisions must train juniors
  },
  "behavioral_nudges": {
    "require_override_rationale": true,
    "credit_human_catch_as_positive_kpi": true  // Frame human corrections as value-add
  },
  "continuous_reassessment": {
    "max_override_rate_before_downgrade": 0.15,  // If >15% overrides, auto-downgrade autonomy
    "auto_downgrade_on_rubber_stamp": true
  },
  "value_realisation_targets": {
    "baseline_manual_minutes": 5.0,
    "hourly_fully_loaded_cost": 220.0,
    "currency": "ZAR"
  }
}
```

---

## Part 3: `air-trace.jsonld` — The Black Box Ledger

Every AI decision and human intervention produces a **Living Governance Record** (Agent Passport) in JSON-LD format:

```json
{
  "@context": {
    "@vocab": "https://open-air-protocol.org",
    "air": "https://airorum.org",
    "popia": "https://popia.co.za",
    "eu_ai_act": "https://artificialintelligenceact.eu"
  },
  "@type": "AirLivingGovernanceRecord",
  "trace_id": "air-za-002",
  "timestamp": "2026-12-12T09:48:27Z",
  
  "air_agent_passport": {
    "uog_id": "uog-za-retention-02",
    "agent_id": "salesforce_einstein_retention",
    "accountable_owner_role": "Head_of_Retention_ZA",
    "kill_switch_state": "active",
    "continuous_reassessment_downgraded": false,
    "air_risk_assessment": {
      "agency": 0.80,
      "impact": 0.85,
      "reach": 0.40,
      "debt_adjusted_air_risk_score": 0.853,
      "air_risk_tier": "TIER_3_HIGH_RISK_AGENTIC"
    }
  },
  
  "organization_context": {
    "org_id": "Test AI",
    "industry": "BPO",
    "geography": "South Africa"
  },
  
  "regulatory_compliance": {
    "air_unit_of_governance_aligned": true,
    "popia_sec71_compliant": true,
    "eu_ai_act_art14_oversight": true,
    "eu_ai_act_art12_logged": true
  },
  
  "execution_chain": [
    {
      "step": 1,
      "daci_role": "driver",
      "actor_type": "ai_agent",
      "actor_id": "salesforce_einstein_retention",
      "proposed_action": "terminate_policy_and_forfeit_deposit",
      "requested_tool": "policy_billing_write",
      "model_confidence": 0.89,
      "required_confidence_gate": 0.993,
      "gate_status": "ESCALATED_TO_APPROVER",
      "escalation_reasons": [
        "BEZOS_ONE_WAY_DOOR_IRREVERSIBLE",
        "FINANCIAL_LIMIT_EXCEEDED_R4200.00>R500.00",
        "POPIA_SEC71_AND_EU_AI_ACT_ART14_MANDATORY_OVERSIGHT"
      ]
    },
    {
      "step": 2,
      "daci_role": "approver",
      "actor_type": "human",
      "actor_id": "bpo_team_leader_04",
      "neuroscience_telemetry": {
        "review_duration_seconds": 31,
        "min_required_seconds": 12,
        "consecutive_review_streak": 4,
        "rubber_stamp_detected": false,
        "vigilance_decrement_alert": false
      },
      "behavioral_telemetry": {
        "decision": "override_and_reject_ai",
        "rationale_tag": "grace_period_exception_applies",
        "positive_catch_kpi_credited": true
      }
    }
  ],
  
  "value_realisation_ledger": {
    "pcr_opportunity_minutes_saved": 0.0,
    "value_leakage_prevented_zar": 4200.00,  // Human catch = prevented loss
    "rework_ai_debt_minutes": 2.0,
    "final_status": "blocked_by_human_catch"
  }
}
```

**Key Metrics in Trace:**
- **PCR Opportunity™ Released** = Productive Capacity Released in minutes (manual work freed by AI)
- **Value Leakage™ Prevented** = R amount saved by human catching AI error (high-value KPI)
- **Rework AI Debt™** = Minutes spent fixing AI mistakes (cost of autonomy)
- **Oversight Integrity Score** = HRI Ã— (1.0 âˆ’ Rubber-Stamp Rate) — health of human review process

---

## Part 4: Integration with Existing _S.I.L.K A.I.R.™ Suite

### 4.1 Data Flow Architecture

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚  _S.I.L.K A.I.R.™ Executive Assessment (3 Engines)     â”‚
â”‚  â”œâ”€ Executive AI Adoption Diagnostic                   â”‚
â”‚  â”œâ”€ Human Readiness Index™ Assessment                  â”‚
â”‚  â””â”€ Enterprise AI Debt / Transformation Diagnostic      â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                 â”‚ (CSV / JSON export)
                 â–¼
         â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
         â”‚  silk_diagnostic      â”‚
         â”‚  _baseline.json       â”‚  Dynamic recalibration
         â”‚  (HRI, Decision Debt, â”‚
         â”‚   Governance Debt,    â”‚
         â”‚   AEDS™)              â”‚
         â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                     â”‚
      â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
      â”‚              â”‚              â”‚
      â–¼              â–¼              â–¼
  air-policy   validate_air.py  dashboard.html
  .schema.json  (Runtime Engine) (Executive Viz)
  (Permission)  
      â”‚              â”‚              â”‚
      â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                     â”‚
                     â–¼
        â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
        â”‚  air-trace.jsonld          â”‚
        â”‚  (Living Governance Record)â”‚
        â”‚  Agent Passports           â”‚
        â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                     â”‚
      â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
      â”‚              â”‚              â”‚
      â–¼              â–¼              â–¼
  POPIA Sec.71  EU AI Act   Audit & Compliance
  Compliance    Art. 14      Reporting
```

### 4.2 Real-Time Governance Loop

1. **Policy Load** (`air-policy.schema.json`) â†’ Specifies UoG boundaries, door types, confidence gates
2. **Baseline Calibration** (SILK diagnostic scores) â†’ Dynamically adjusts confidence threshold
3. **CRM Event In** (Salesforce/NICE CXone transaction) â†’ Triggers UoG evaluation
4. **Confidence Gate Check** â†’ AI confidence vs. debt-adjusted threshold
5. **Risk Tiering** â†’ AIR Agency/Impact/Reach scored, multiplied by organizational debt
6. **Escalation Rules** â†’ Kill-switch? Unauthorized tool? One-Way Door? Material legal impact? â†’ Escalate or execute
7. **Decision Logged** â†’ `air-trace.jsonld` appended with full execution chain
8. **Neuroscience Guardrails** â†’ Human review latency and streak tracked; rubber-stamp alerts triggered
9. **Continuous Reassessment** â†’ If override rate > threshold or rubber-stamping detected â†’ auto-downgrade UoG autonomy
10. **Value Realization** â†’ PCR saved, leakage prevented, rework minutes calculated and published to dashboard

### 4.3 Shared Configuration Layer

All three diagnostic modules and the governance engine read from one `air-config.json`:

```json
{
  "organisation": "Test AI",
  "industry": "BPO",
  "geography": "South Africa",
  "silk_diagnostic_baseline_path": "./silk-baseline-export.csv",
  "regulatory_active_frameworks": ["AIR-UNIT-OF-GOVERNANCE-2026", "ZA-POPIA", "EU-AI-ACT"],
  "ai_platforms": ["Salesforce Einstein", "NICE CXone"],
  "dashboard_mode": "executive_governance",
  "trace_output_path": "./air-trace.jsonld",
  "neuroscience_enabled": true,
  "behavioral_nudges_enabled": true
}
```

---

## Part 5: Branding & Styling Alignment (_S.I.L.K A.I.R.™ Design System)

### 5.1 Color Palette (from SILK Assessment Suite)

```css
:root {
  --silk-navy: #0b1f35;        /* Primary: Professional, authoritative */
  --silk-gold: #d9a441;        /* Accent: Premium, human touch */
  --silk-grey: #f3f5f7;        /* Background: Light, clean */
  --text-primary: #1d2939;     /* High contrast text */
  --text-muted: #6b7280;       /* Secondary text, muted */
  --border: #e5e7eb;           /* Subtle dividers */
  --surface: #ffffff;          /* Cards, elevated surfaces */
  --success: #10b981;          /* Green: Autonomous, positive */
  --warning: #f59e0b;          /* Amber: Caution, rubber-stamp alerts */
  --error: #ef4444;            /* Red: Blocked, high-risk, downgrades */
  --info: #3b82f6;             /* Blue: Information, confidence gates */
  --data-tier-1: #10b981;      /* TIER_1 (Low Risk) */
  --data-tier-2: #f59e0b;      /* TIER_2 (Moderate Risk) */
  --data-tier-3: #ef4444;      /* TIER_3 (High Risk) */
}
```

### 5.2 Typography

- **Font Stack:** 'Segoe UI', Arial, sans-serif (system default for accessibility)
- **Headings:** 700 weight, letter-spacing -0.02em (tighter for emphasis)
- **Body:** 400 weight, 1.5 line-height (readable)
- **Data Labels:** 600 weight, 0.75rem, uppercase, 0.05em letter-spacing

### 5.3 Card Layout Pattern

All dashboard cards follow this structure:

```html
<div class="card silk-card">
  <h3>
    _S.I.L.K Dimension Title
    <span class="badge badge-primary">Status Badge</span>
  </h3>
  <div class="discipline">Brief description of SILK discipline</div>
  <div class="metric-row">
    <span>Metric Label</span>
    <strong>Metric Value</strong>
  </div>
  <!-- More metric-rows -->
</div>
```

### 5.4 Badge System

```css
.badge {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  display: inline-block;
}

.badge-green   { background: rgba(16,185,129,0.2); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.4); } /* Autonomous, positive */
.badge-amber   { background: rgba(245,158,11,0.2); color: #fcd34d; border: 1px solid rgba(245,158,11,0.4); } /* Caution, rubber-stamp */
.badge-red     { background: rgba(239,68,68,0.2); color: #fca5a5; border: 1px solid rgba(239,68,68,0.4); } /* High-risk, blocked, downgraded */
.badge-blue    { background: rgba(56,189,248,0.2); color: #7dd3fc; border: 1px solid rgba(56,189,248,0.4); } /* Information, oversight */
.badge-purple  { background: rgba(168,85,247,0.2); color: #d8b4fe; border: 1px solid rgba(168,85,247,0.4); } /* AIR aligned, protocol spec */
```

---

## Part 6: Running the Protocol Locally

### 6.1 Prerequisites

- Python 3.9+
- Node.js (for dashboard hosting)
- CSV export from _S.I.L.K A.I.R.™ diagnostics

### 6.2 Execute Runtime Engine

```bash
python validate_air.py
# Output: air-trace.jsonld (Living Governance Record)
# Output: Executive summary to stdout
```

### 6.3 Load Dashboard

```bash
# Host dashboard locally
python -m http.server 8000
# Open http://localhost:8000/dashboard.html
# Upload air-trace.jsonld to load live governance records
```

---

## Part 7: Compliance & Audit Trail

### 7.1 POPIA Sec. 71 (Automated Decision Safeguards)

âœ… **Requirement:** Organization must have human review of automated decisions with material legal/personal impact.

**How Protocol Satisfies:**
- One-Way Doors with material_legal_or_personal_impact flag automatically escalate to human Approver
- Execution chain logs all escalation reasons, human review duration, and override decisions
- JSON-LD trace provides tamper-evident audit trail

### 7.2 EU AI Act Art. 14 (High-Risk AI Oversight)

âœ… **Requirement:** High-risk AI must have documented human oversight, risk logging, and monitoring.

**How Protocol Satisfies:**
- TIER_3_HIGH_RISK_AGENTIC UoGs log AIR risk scores and debt-adjusted thresholds
- Neuroscience guardrails (review latency, fatigue alerts) provide continuous monitoring
- Living Governance Records capture every decision with regulatory compliance flags

### 7.3 ISO-IEC 42001 (AI Management Systems)

âœ… **Requirement:** AI risks identified, documented, and monitored.

**How Protocol Satisfies:**
- Decision Debt™, Governance Debt™, Agentic AI Debt™ provide formal risk taxonomy
- Continuous reassessment mechanism auto-downgrades autonomy on oversight drift
- Executive dashboard publishes risk tier distribution and downgrade count

---

## Part 8: FAQ & Troubleshooting

**Q: Can I run this without SILK diagnostic export?**
A: Yes. `validate_air.py` ships with a calibrated South African BPO baseline (HRI=0.619, AEDS=0.732).

**Q: How often should I recalibrate the baseline?**
A: Quarterly (after leadership workshops) or immediately if override rate spikes >15%.

**Q: What if my organization is multi-geography?**
A: Create separate UoGs and policies per geography; trace logs aggregate in one dashboard for executive comparison.

**Q: How does this integrate with our existing CRM?**
A: `air-policy.schema.json` defines permitted tools per UoG. Your CRM orchestration layer reads the policy, evaluates each transaction, and logs outcome to `air-trace.jsonld`.

---

## Part 9: Glossary

| Term | Definition |
|:---|:---|
| **_S.I.L.K A.I.R.™** | AI Adoption Intelligence & Reinforcement platform (Structure, Integration, Linkages, Kinetics) |
| **Decision Debt™** | Strategic/structural gaps in decision-making authority & clarity |
| **Governance Debt™** | Control, oversight, and compliance capability gaps |
| **Agentic AI Debt™** | AI-specific autonomy, explainability, and audit trail gaps |
| **Value Realisation Debt™** | Measured ROI realization risk; gap between AI capability and business impact |
| **PCR Opportunity™ Released** | Productive Capacity Released; minutes of manual work eliminated by AI automation |
| **Value Leakage™ Prevented** | R amount saved by human catching AI error (high-value KPI for governance justification) |
| **Rework AI Debt™** | Minutes spent fixing AI mistakes; direct cost of unsupervised autonomy |
| **Oversight Integrity Score** | HRI Ã— (1.0 âˆ’ Rubber-Stamp Rate); health of human review process |
| **Unit of Governance (UoG)** | Smallest independently governable agent/workflow with owner, autonomy limits, and kill-switch |
| **Agentic Risk Tiering** | Agency, Impact, Reach scored and adjusted by organizational debt; determines TIER_1/2/3 |
| **Bezos Two-Way Door** | Fully reversible decision; AI can execute autonomously if confidence threshold met |
| **Bezos One-Way Door** | Irreversible decision (financial, legal, personal impact); mandatory human Approver |
| **DACI** | Driver, Approver, Contributors, Informed — decision rights matrix |
| **Rubber-Stamp Alert** | Human review < 12s; indicates insufficient cognitive engagement |
| **Vigilance Fatigue Alert** | Human consecutive review streak > 15; indicates cognitive overload risk |
| **Agent Passport** | JSON-LD Living Governance Record with full execution chain, compliance flags, and value ledger |

---

## License

Released under **Apache 2.0 License** as an open standard. Commercial support, certified audits, and enterprise dashboards by **_S.I.L.K Intelligence**.

---

**Version History**
- v0.1 (Nov 2026): Initial schema, basic one-way/two-way door classification
- v0.1 (Dec 2026): Added AIR risk tiering, neuroscience guardrails, behavioral science nudges, continuous reassessment, _S.I.L.K A.I.R.™ diagnostic baseline integration, _S.I.L.K A.I.R.™ branding alignment

---

**Last Updated:** Dec 12, 2026 | **Status:** Production (v0.1.0 Stable)

