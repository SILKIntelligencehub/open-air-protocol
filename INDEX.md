# Open A.I.R. Protocol v0.1 — Index & File Guide

**Prepared for:** S.I.L.K Intelligence | **Date:** December 12, 2026 | **Status:** âœ… **PRODUCTION READY**

---

## ðŸ“‘ Complete File Index

### **START HERE** ðŸ‘ˆ

| Priority | File | Purpose | Read Time |
|:---|:---|:---|---:|
| **1ï¸âƒ£ ESSENTIAL** | [HANDOFF-SUMMARY.md](#handoff-summarycmd) | Executive overview & deployment checklist | 10 min |
| **2ï¸âƒ£ ESSENTIAL** | [README-HANDOFF.md](#readme-handoffmd) | Quick start (5-min) + FAQ | 15 min |
| **3ï¸âƒ£ TECHNICAL** | [OPEN-AIR-PROTOCOL-v0.1-SPECIFICATION.md](#open-air-protocolv02-specificationmd) | Complete formal specification (9 sections) | 45 min |
| **4ï¸âƒ£ INTEGRATION** | [INTEGRATION-GUIDE.md](#integration-guidemd) | Visual architecture & data flows | 20 min |

---

## ðŸ“‚ Detailed File Guide

### **1. HANDOFF-SUMMARY.md**
**What it is:** One-page executive overview  
**Who should read:** C-suite, project leads, decision makers  
**Key sections:**
- What's been built (deliverables table)
- Key features at a glance
- Branding alignment details
- Regulatory compliance checklist
- 5-minute quick start
- Deployment checklist (4 phases)
- FAQ

**Action items:**
- [ ] Review key features section
- [ ] Check branding colors match your palette
- [ ] Print deployment checklist for your team

---

### **2. README-HANDOFF.md**
**What it is:** Quick start guide + integration reference  
**Who should read:** Implementation team, integrators, ops leads  
**Key sections:**
- 5-minute quick start (Step 1-3)
- Key features explained (7 items)
- Integration points (data flow diagram)
- Configuration & customization
- Glossary (quick reference)
- Next steps (4 phases)

**How to use:**
1. Read Part 1 (What You Have) for overview
2. Follow Part 2 (Quick Start) to get running in 5 minutes
3. Reference Part 3 (Integration Points) when connecting to CRM
4. Use glossary for terminology lookup

**Action items:**
- [ ] Run the 5-minute quick start
- [ ] Load dashboard-branded.html in your browser
- [ ] Confirm all 7 key features make sense for your use case

---

### **3. OPEN-AIR-PROTOCOL-v0.1-SPECIFICATION.md**
**What it is:** Formal technical specification (21.6 KB)  
**Who should read:** Engineers, architects, compliance auditors  
**Structure (9 Parts):**

| Part | Title | Content |
|:---|:---|:---|
| **1** | Architecture & Principles | 5 subsections on baseline, gates, UoG, risk tiering, Bezos Doors |
| **2** | air-policy.schema.json | Complete schema structure (org, baseline, compliance, UoG array) |
| **3** | air-trace.jsonld | Full JSON-LD example with all nested fields |
| **4** | Integration with Existing Suite | 3 subsections: data flow, real-time loop, shared config |
| **5** | Branding & Styling | Color palette, typography, card layout, badge system |
| **6** | Running Locally | Prerequisites, Python engine, dashboard hosting |
| **7** | Compliance & Audit Trail | POPIA, EU AI Act, ISO-IEC 42001 mappings |
| **8** | FAQ & Troubleshooting | 5 common questions answered |
| **9** | Glossary | 20+ terms defined |

**How to use:**
- Sections 1-4: Implementation & architecture decisions
- Section 5: Brand compliance verification
- Section 7: Regulatory alignment check
- Section 9: Terminology lookup

**Action items:**
- [ ] Read Part 1 (Architecture & Principles) for formulas
- [ ] Cross-reference your compliance requirements with Part 7
- [ ] Confirm all trademark symbols (™) are present and correct

---

### **4. INTEGRATION-GUIDE.md**
**What it is:** Visual architecture document (33.3 KB)  
**Who should read:** Solution architects, integrators, CRM engineers  
**Key sections:**

1. **System Architecture Diagram** (ASCII art)
   - Shows flow from SILK diagnostics â†’ policy â†’ engine â†’ traces â†’ dashboard

2. **Data Flow: CRM Event â†’ Governance Decision** (10-step diagram)
   - Every step from event intake through logging and reassessment

3. **Dashboard Layout & SILK Dimension Mapping** (ASCII)
   - Visual representation of all dashboard sections

4. **Compliance Mapping Matrix** (table)
   - POPIA, EU AI Act, ISO-IEC 42001, NIST RMF alignment

5. **Decision Gate Flow** (decision tree)
   - Confidence gate â†’ escalation â†’ human review â†’ decision â†’ logging

6. **Value Realization Calculation** (formulas)
   - PCR value, leakage prevented, rework cost = net value

7. **Configuration Quick Reference** (JSON snippets)
   - air-config.json and air-policy.schema.json structure

**How to use:**
- Print diagrams for whiteboard/presentation
- Use decision gate flow for training materials
- Reference compliance matrix for audit prep
- Copy configuration snippets to your implementation

**Action items:**
- [ ] Print and annotate the system architecture diagram
- [ ] Walk through data flow with your CRM team
- [ ] Use compliance matrix for stakeholder presentations

---

### **5. dashboard-branded.html** ðŸŽ¨
**What it is:** Executive dashboard (production-ready)  
**Who should use:** Executives, ops leads, DACI approvers  
**Features:**
- SILK Navy/Gold branding
- Status banner (org profile, debt classification, confidence gate, frameworks)
- 5 Executive KPI cards (net value, leakage, PCR, integrity, downgrades)
- 4 _S.I.L.K A.I.R.™ Dimension cards (S-I-L-K mapping)
- Living Governance Record Ledger (interactive trace table)
- File upload for air-trace.jsonld
- Demo data included

**How to run:**
```bash
cd C:\Users\Buhle\OneDrive\Documents\SILK AIR Gov
python -m http.server 8000
# Open: http://localhost:8000/dashboard-branded.html
```

**How to use:**
1. Upload any `air-trace.jsonld` file (from validate_air.py output)
2. Dashboard auto-renders all metrics
3. Click "Reset Demo Data" to reload sample traces
4. Hover over cards for details

**Customization:**
- Edit `:root` CSS variables to change colors
- Modify card labels in HTML `<div class="card-label">`
- Change demo data in `dashboard-logic.js` (defaultTraces array)

---

### **6. dashboard-logic.js** âš™ï¸
**What it is:** Dashboard rendering engine (JavaScript)  
**Who should touch:** Frontend engineers, data visualization specialists  
**Key functions:**
- `renderDashboard(traces)` — Main aggregation & rendering logic
- `defaultTraces` — Sample data (3 traces with different outcomes)
- File upload listener — Parses JSON-LD from user upload
- KPI calculations — PCR, leakage, integrity score, downgrades

**How it works:**
1. User uploads `air-trace.jsonld` file
2. Script parses JSON array
3. For each trace:
   - Counts two-way/one-way doors
   - Tracks rubber-stamps, fatigue alerts
   - Aggregates value metrics
   - Renders table row with SILK styling
4. Updates all KPI cards with aggregated numbers

**Customization:**
- Change hourly rate (currently 220 ZAR)
- Adjust HRI baseline (currently 0.619)
- Add new KPI calculations in `renderDashboard()`

---

### **7. air-config.json** âš™ï¸
**What it is:** Shared configuration layer (1.7 KB)  
**Who should edit:** Implementation lead  
**Key fields:**
- `organisation` — Your org name
- `industry` — BPO | Financial Services | Public Sector
- `geography` — For regulatory compliance
- `silk_diagnostic_baseline` — HRI, Decision Debt, Governance Debt, etc.
- `governance_parameters` — Thresholds for gates, review times, fatigue limits
- `regulatory_active_frameworks` — AIR, POPIA, EU AI Act, ISO-IEC
- `trace_output` — Path to air-trace.jsonld output

**Before production:**
- [ ] Update all `organisation`, `industry`, `geography` fields
- [ ] Load your SILK diagnostic export (replace baseline numbers)
- [ ] Adjust `min_human_review_seconds` if needed
- [ ] Adjust `max_consecutive_reviews` if needed
- [ ] Confirm all active frameworks are correct

---

### **8. air-policy.schema.json** ðŸ“‹
**What it is:** Machine-executable governance policy (JSON Schema v0.1)  
**Who should edit:** Governance architect, compliance lead  
**Key sections:**
1. `protocol_version` — Always "0.1.0"
2. `organization_context` — Org ID, industry, geography, tech stack
3. `silk_diagnostic_baseline` — Recalibration data
4. `regulatory_compliance` — Active frameworks & checks
5. `units_of_governance` — Array of UoG definitions (each defines one AI agent/workflow)

**Each UoG includes:**
- `uog_id` — Unique identifier (e.g., "uog-za-triage-01")
- `door_type` — "one_way_door" or "two_way_door"
- `autonomy_mode` — "autonomous_execute" | "human_in_the_loop" | "human_only_skill_reserve"
- `air_risk_tiering` — Agency, Impact, Reach scores
- `daci` — Driver, Approver, Contributors, Informed roles
- `neuroscience_guardrails` — min_human_review_seconds, max_consecutive_reviews
- `behavioral_nudges` — override_rationale, positive_catch_KPI settings

**Before production:**
- [ ] Add an entry for each AI agent/workflow you want to govern
- [ ] Classify each as one-way or two-way door
- [ ] Set permitted tools and kill-switch endpoints
- [ ] Define DACI roles for escalation

---

### **9. validate_air.py** ðŸ”§
**What it is:** Python runtime governance engine (18.9 KB)  
**Who should run:** DevOps, data engineers  
**Key classes:**
- `OpenAirGovernanceEngine` — Main evaluation logic
- Methods:
  - `from_silk_csv()` — Load diagnostic baseline from CSV
  - `compute_air_risk_score()` — Calculate debt-adjusted risk tier
  - `calculate_dynamic_confidence_threshold()` — Compute gates
  - `evaluate_crm_event()` — Process single CRM transaction
  - `generate_executive_summary()` — Aggregate metrics

**How to run:**
```bash
cd C:\Users\Buhle\OneDrive\Documents\SILK AIR Gov
python validate_air.py
# Output: air-trace.jsonld + executive summary to console
```

**Input:**
- SILK diagnostic CSV file (optional; uses hardcoded baseline if absent)
- Sample CRM events (hardcoded in `if __name__ == "__main__"`)

**Output:**
- `air-trace.jsonld` — Living Governance Records (JSON-LD)
- Console: Executive summary with KPIs

**Before production:**
- [ ] Connect to your actual CRM data source (Salesforce, NICE CXone)
- [ ] Load your SILK diagnostic CSV export
- [ ] Map your CRM events to the schema (trace_id, uog_id, etc.)
- [ ] Set up as scheduled job (daily/hourly)

---

### **10. examples/air-trace-example.jsonld** ðŸ“„
**What it is:** Sample Living Governance Record (2.2 KB)  
**Who should read:** Anyone learning the trace format  
**Contains:**
- 1 complete Unit of Governance Passport
- Full execution chain (AI proposal â†’ escalation â†’ human decision)
- Neuroscience & behavioral telemetry
- Compliance flags & value ledger

**How to use:**
- Load this into dashboard-branded.html to see sample visualization
- Reference when building your own traces
- Share with compliance teams as audit trail example

---

## ðŸ—ºï¸ Reading Path by Role

### **Executive Sponsor**
1. Read: HANDOFF-SUMMARY.md (10 min)
2. Skim: OPEN-AIR-PROTOCOL-v0.1-SPECIFICATION.md Part 5 (Branding)
3. Action: Review deployment checklist

### **CXO / Head of Operations**
1. Read: README-HANDOFF.md (15 min)
2. Review: INTEGRATION-GUIDE.md sections 1-3 (20 min)
3. Action: Schedule 5-minute quick start demo

### **Solution Architect**
1. Read: OPEN-AIR-PROTOCOL-v0.1-SPECIFICATION.md Parts 1-4 (30 min)
2. Review: INTEGRATION-GUIDE.md (20 min)
3. Action: Map your CRM events to UoG schema

### **Data / CRM Engineer**
1. Read: README-HANDOFF.md Part 3 (Integration Points) (5 min)
2. Study: INTEGRATION-GUIDE.md data flow section (10 min)
3. Reference: air-policy.schema.json structure (10 min)
4. Action: Connect validate_air.py to your data source

### **Dashboard / Frontend Engineer**
1. Read: dashboard-logic.js code (10 min)
2. Review: INTEGRATION-GUIDE.md dashboard layout (5 min)
3. Load: dashboard-branded.html and test file upload (5 min)
4. Action: Customize colors/labels or connect to live trace feed

### **Compliance / Audit**
1. Read: OPEN-AIR-PROTOCOL-v0.1-SPECIFICATION.md Part 7 (10 min)
2. Review: INTEGRATION-GUIDE.md compliance matrix (5 min)
3. Load: examples/air-trace-example.jsonld to dashboard (5 min)
4. Action: Confirm audit trail meets requirements

### **DACI Approvers (Human Reviewers)**
1. Watch: 2-minute dashboard demo
2. Read: README-HANDOFF.md glossary (10 min)
3. Learn: What "rubber-stamp alerts" mean (fatigued reviews)
4. Learn: How "positive catch KPIs" work (your catches = value creation)
5. Action: Understand kill-switch procedures

---

## âœ… Pre-Deployment Checklist

### **Week 1: Validation**
- [ ] All team members read appropriate docs
- [ ] Run `python validate_air.py` with sample data
- [ ] Load `dashboard-branded.html` and upload sample trace
- [ ] Confirm dashboard branding matches SILK A.I.R.™ palette
- [ ] Review all trademark symbols (™) are present

### **Week 2-3: Integration**
- [ ] Connect validate_air.py to CRM data source
- [ ] Map CRM events to air-policy.schema.json UoG schema
- [ ] Load your SILK diagnostic export (baseline calibration)
- [ ] Customize air-config.json for your organization
- [ ] Test end-to-end (CRM event â†’ trace â†’ dashboard)

### **Week 4: Deployment**
- [ ] Deploy dashboard-branded.html to production domain
- [ ] Set up validate_air.py as scheduled job
- [ ] Configure auto-append to air-trace.jsonld
- [ ] Brief DACI matrix on procedures
- [ ] Pilot 1-2 high-risk workflows

### **Month 2: Activation**
- [ ] Configure neuroscience guardrails
- [ ] Monitor rubber-stamp and fatigue alerts
- [ ] Publish weekly oversight integrity scores
- [ ] Measure: PCR saved, leakage prevented, rework cost
- [ ] Review: Continuous reassessment auto-downgrades

---

## ðŸ“ž Quick Answers

**Q: Where do I start?**  
A: Read HANDOFF-SUMMARY.md first (10 min), then follow the 5-minute quick start in README-HANDOFF.md.

**Q: How do I customize colors?**  
A: Edit the `:root` CSS variables in dashboard-branded.html (top of <style> section).

**Q: How do I add my CRM events?**  
A: Modify `sample_crm_events` list in validate_air.py, or connect to live Salesforce/NICE CXone feed.

**Q: How do I load my SILK baseline?**  
A: Export CSV from your _S.I.L.K A.I.R.™ assessment, then run: `OpenAirGovernanceEngine.from_silk_csv("your_file.csv")`

**Q: What does "rubber-stamp alert" mean?**  
A: Human review < 12 seconds = likely insufficient cognitive engagement â†’ system auto-downgrades AI autonomy for that UoG.

**Q: How do I interpret "Value Leakage™ Prevented"?**  
A: When a human catches an AI error (especially financial), that's counted as high-value governance — it's framed as value creation, not just risk management.

**Q: What's the difference between TIER_1, TIER_2, TIER_3?**  
A: TIER_1 (low risk) = AI can execute autonomously; TIER_2 (moderate) = human-in-the-loop; TIER_3 (high risk) = mandatory human Approver.

**Q: How often should I recalibrate my confidence gate?**  
A: Quarterly (after leadership workshops) or immediately if override rate exceeds 15%.

---

## ðŸŽ¯ Success Criteria

Your Open A.I.R. Protocol v0.1 is successfully deployed when:

- âœ… Dashboard loads with SILK branding (Navy + Gold)
- âœ… All 5 KPI cards show values (net value, leakage, PCR, integrity, downgrades)
- âœ… All 4 SILK Dimension cards populate correctly
- âœ… Trace ledger table renders at least 3 sample transactions
- âœ… File upload works (you can load custom air-trace.jsonld)
- âœ… Confidence gate calculated correctly from your SILK baseline
- âœ… All UoGs classified into TIER_1/2/3 based on risk
- âœ… Rubber-stamp and fatigue alerts trigger appropriately
- âœ… Executive team can access dashboard and understand KPIs
- âœ… Compliance audit confirms POPIA Sec. 71 + EU AI Act alignment

---

## ðŸ“š Additional Resources

| Resource | Location | Purpose |
|:---|:---|:---|
| Sample traces | examples/air-trace-example.jsonld | Reference format |
| Configuration template | air-config.json | Customize for your org |
| Policy schema | air-policy.schema.json | Define your UoGs |
| Dashboard demo | dashboard-branded.html | Load this in browser |
| Runtime engine | validate_air.py | Execute governance logic |
| Glossary | OPEN-AIR-PROTOCOL-v0.1-SPECIFICATION.md Part 9 | Terminology lookup |

---

## âœ¨ Ready to Go

You have everything needed to deploy the Open A.I.R. Protocol v0.1 governance engine. All files are production-ready, branded, and compliance-aligned.

**Next step:** Read HANDOFF-SUMMARY.md, then run the 5-minute quick start.

---

**Version:** 0.1.0 | **Status:** âœ… Production Ready | **Last Updated:** December 12, 2026


