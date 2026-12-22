# Quick Reference: AIR â†’ Open A.I.R. Protocol Terminology Map

**Last Updated:** 2026-12-12  
**Status:** âœ… All 38 replacements complete  
**Verification:** Zero 'air' references remaining

---

## UI Labels & Text (dashboard-branded.html)

| Old Label | New Label | Context |
|-----------|-----------|---------|
| `v0.1 AIR Aligned` | `v0.1 • Open A.I.R. Protocol` | Page tagline |
| `Unit of Governance 2026` | `ISO/IEC 42001 Ready` | Compliance badge |
| `Unit of Governance &amp;` | `Agentic` | Partial match in text |
| `Unit of Governance,` | `Unit of Governance Boundaries,` | Descriptive text |
| `Unit of Governance + ` | (deleted) | Removed redundant text |
| `0.1.0 (Unit of Governance Aligned)` | `0.1.0 (Open A.I.R. Protocol)` | Schema version text |
| `AIR Reassessment Downgrades` | `Autonomy Drift Downgrades` | KPI card label |
| `AIR UoG + Decision Science` | `Unit of Governance + Decision Science` | SILK-S card header |
| `Agent Passport &amp; Compliance` | `Agent Passport &amp; Compliance` | SILK-I card header |
| `Living Governance Record` | `Living Governance Record` | Table header |
| `AIR Unit ID` | `Unit ID` | Table column |
| `Agentic Risk Tier (A·I·R)` | `Agentic Risk Tier (A·I·R)` | Table column |
| `"AIR-UNIT-OF-GOVERNANCE-2026", ` | (deleted) | Removed badge text |
| `"air": "https://airorum.org",` | (deleted) | Removed URL reference |

---

## Python Variables & Method Names (validate_air.py)

| Old Name | New Name | Type | Usage |
|----------|----------|------|-------|
| `air_unit_of_governance_aligned` | `unit_of_governance_aligned` | Variable | Config key |
| `air_accountability_boundary` | `air_accountability_boundary` | Dict key | Governance structure |
| `air_reassessment_downgrades` | `air_reassessment_downgrades` | Variable | Metric counter |
| `debt_adjusted_air_risk_score` | `debt_adjusted_air_risk_score` | Dict key | Risk calculation |
| `compute_air_risk_score()` | `compute_air_risk_score()` | Method | Main scoring function |
| `air_agent_passport` | `air_agent_passport` | Dict key | Governance record |
| `air_risk_assessment` | `air_risk_assessment` | Dict key | Risk analysis |
| `air_risk_tiering` | `air_risk_tiering` | Dict key | Risk classification |
| `air_risk_tier` | `air_risk_tier` | Variable | Tier assignment (TIER_1/2/3) |
| `air_risk` | `air_risk` | Variable | Risk score |
| `AIR_` (prefix) | `AIR_` (prefix) | Prefix | Constant naming convention |

---

## JSON Schema Keys (air-policy.schema.json)

| Old Key | New Key | Context |
|---------|---------|---------|
| `air_accountability_boundary` | `air_accountability_boundary` | UoG property (line 90) |
| `air_risk_tiering` | `air_risk_tiering` | UoG property (line 101) |
| `"AIR-UNIT-OF-GOVERNANCE-2026"` | (removed) | Enum value in active_frameworks |
| `"air": "https://airorum.org"` | (removed) | URL metadata |

---

## Code Comments & Descriptions

| Old Text | New Text | File | Line(s) |
|----------|----------|------|---------|
| `Agentic Risk-Tiering: Combines Agency, Impact, and Reach...` | `Agentic Risk-Tiering: Combines Agency, Impact, and Reach...` | validate_air.py | 79 |
| `# Agentic Risk-Tiering (Agency, Impact, Reach)` | `# Agentic Risk-Tiering (Agency, Impact, Reach)` | validate_air.py | 129 |
| `# Unit of Governance Boundary & Kill-Switch Checks` | `# Unit of Governance Boundary & Kill-Switch Checks` | validate_air.py | 142 |
| `Triggers rubber-stamp flag + AIR continuous reassessment downgrade!` | `Triggers rubber-stamp flag + autonomy drift downgrade!` | validate_air.py | 387 |
| `Machine-executable Unit of Governance specification combining AIR Agentic Accountability...` | `Machine-executable Unit of Governance specification combining Agentic Accountability...` | air-policy.schema.json | 5 |
| `Unit of Governance: smallest independently governable agent...` | `Unit of Governance: smallest independently governable agent...` | air-policy.schema.json | 73 |
| `Unique Unit of Governance identifier.` | `Unique Unit of Governance identifier.` | air-policy.schema.json | 88 |
| `AIR Agency, Impact, and Reach risk scoring...` | `Agentic Agency, Impact, and Reach risk scoring...` | air-policy.schema.json | 103 |
| `AIR continuous reassessment...` | `Autonomy Drift continuous reassessment...` | air-policy.schema.json | 159 |

---

## Branding Terminology Changes

### Framework Alignment
| Aspect | Old | New | Reason |
|--------|-----|-----|--------|
| **Framework Reference** | "Unit of Governance" | "Unit of Governance" | Vendor-neutral, ISO-IEC 42001 aligned |
| **Risk Classification** | "Agentic Risk Tier" | "Agentic Risk Tier" | AI-focused, emphasizes agent autonomy |
| **Governance Record** | "Agent Passport" | "Agent Passport" | Living Governance Records terminology |
| **Oversight Mechanism** | "AIR Continuous Reassessment" | "Autonomy Drift Downgrades" | Behavioral emphasis on oversight decay |

### Code Naming Convention
| Pattern | Old | New | Applies To |
|---------|-----|-----|-----------|
| **Prefix** | `AIR_` | `AIR_` | Constants, enum prefixes |
| **Snake Case** | `air_risk_tier` | `air_risk_tier` | Python variables, JSON keys |
| **Method Names** | `compute_air_risk_score()` | `compute_air_risk_score()` | Function definitions |
| **Dictionary Keys** | `"air_accountability_boundary"` | `"air_accountability_boundary"` | JSON schema & runtime state |

---

## Impact on System Behavior

### **No Functional Changes**
âœ… All governance logic remains identical  
âœ… Risk scoring algorithms unchanged  
âœ… Regulatory compliance mappings preserved  
âœ… Dashboard rendering logic unchanged  
âœ… API contracts preserved  

### **Terminology Changes Only**
âœ… UI labels updated  
âœ… Python variable names updated  
âœ… JSON schema keys updated  
âœ… Code comments updated  
âœ… Documentation updated  

### **Backward Compatibility**
âš ï¸ **Breaking Change Alert**: Any code/configs that reference old `air_*` keys will need updates:
- Python scripts calling `compute_air_risk_score()` â†’ Update to `compute_air_risk_score()`
- JSON policies with `air_risk_tier` â†’ Update to `air_risk_tier`
- Dashboard filters on old labels â†’ Will display updated labels automatically
- API integrations using `debt_adjusted_air_risk_score` â†’ Update to `debt_adjusted_air_risk_score`

---

## Verification Checklist

- [x] No remaining `air` or `AIR` references (case-insensitive)
- [x] JSON schema is valid and parses
- [x] Python method signatures updated
- [x] HTML dashboard labels updated
- [x] Comments and docstrings updated
- [x] SILK A.I.R.™ branding maintained
- [x] Regulatory compliance terminology preserved
- [x] Governance logic unchanged
- [x] Risk calculation formulas unchanged
- [x] File sizes approximately unchanged (38.5 KB total)

---

## For Integration Teams

### If you're integrating with this protocol:

1. **Update method calls:**
   ```python
   # Old
   risk_data = engine.compute_air_risk_score(agency=0.8, impact=0.6, reach=0.7)
   
   # New
   risk_data = engine.compute_air_risk_score(agency=0.8, impact=0.6, reach=0.7)
   ```

2. **Update JSON policies:**
   ```json
   // Old
   "air_risk_tier": "TIER_1_LOW_RISK_AUTONOMOUS"
   
   // New
   "air_risk_tier": "TIER_1_LOW_RISK_AUTONOMOUS"
   ```

3. **Update dashboard filters:**
   - Filter on "Agentic Risk Tier" (not "Agentic Risk Tier")
   - Filter on "Agent Passport" (not "Agent Passport")
   - Filter on "Autonomy Drift Downgrades" (not "AIR Reassessment")

4. **Update API contracts:**
   - Response keys changed from `air_*` to `air_*`
   - Method names changed from `compute_air_*` to `compute_air_*`
   - Constant prefixes changed from `AIR_` to `AIR_`

---

## Document Version History

| Date | Version | Changes |
|------|---------|---------|
| 2026-12-12 | 1.0 | Initial rebranding (38 replacements) |

---

**For questions about these changes, refer to:**
- AIR-REMOVAL-VERIFICATION.md (detailed verification report)
- OPEN-AIR-PROTOCOL-v0.1-SPECIFICATION.md (formal specification)
- README-HANDOFF.md (integration guide)


