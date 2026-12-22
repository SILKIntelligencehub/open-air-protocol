// _S.I.L.K A.I.R.™ Dashboard Logic (v0.1)
// Renders WEF Living Governance Records & Agent Passports with SILK branding

const defaultTraces = [
  {
    trace_id: "air-za-001",
    wef_agent_passport: {
      uog_id: "uog-za-triage-01",
      agent_id: "salesforce_einstein_triage",
      accountable_owner_role: "BPO_Operations_Lead",
      kill_switch_state: "active",
      continuous_reassessment_downgraded: false,
      wef_risk_assessment: { 
        agency: 0.25, impact: 0.15, reach: 0.20, 
        debt_adjusted_wef_risk_score: 0.25, 
        wef_risk_tier: "TIER_1_LOW_RISK_AUTONOMOUS" 
      }
    },
    organization_context: { org_id: "Test AI", industry: "BPO", geography: "South Africa" },
    execution_chain: [
      { 
        daci_role: "driver", actor_id: "salesforce_einstein_triage", 
        proposed_action: "categorize_billing_inquiry_and_send_faq", 
        gate_status: "AUTONOMOUS_GREEN_LIGHT",
        model_confidence: 0.98
      }
    ],
    value_realisation_ledger: { 
      pcr_opportunity_minutes_saved: 4.5, 
      value_leakage_prevented_zar: 0, 
      rework_ai_debt_minutes: 0, 
      final_status: "executed_autonomously" 
    }
  },
  {
    trace_id: "air-za-002",
    wef_agent_passport: {
      uog_id: "uog-za-retention-02",
      agent_id: "salesforce_einstein_retention",
      accountable_owner_role: "Head_of_Retention_ZA",
      kill_switch_state: "active",
      continuous_reassessment_downgraded: false,
      wef_risk_assessment: { 
        agency: 0.80, impact: 0.85, reach: 0.40, 
        debt_adjusted_wef_risk_score: 0.853, 
        wef_risk_tier: "TIER_3_HIGH_RISK_AGENTIC" 
      }
    },
    organization_context: { org_id: "Test AI", industry: "BPO", geography: "South Africa" },
    execution_chain: [
      { 
        daci_role: "driver", actor_id: "salesforce_einstein_retention", 
        proposed_action: "terminate_policy_and_forfeit_deposit", 
        gate_status: "ESCALATED_TO_APPROVER",
        model_confidence: 0.89
      },
      { 
        daci_role: "approver", actor_id: "bpo_team_leader_04",
        neuroscience_telemetry: { 
          review_duration_seconds: 31, 
          consecutive_review_streak: 4, 
          rubber_stamp_detected: false, 
          vigilance_decrement_alert: false 
        },
        behavioral_telemetry: { 
          decision: "override_and_reject_ai", 
          rationale_tag: "grace_period_exception_applies" 
        }
      }
    ],
    value_realisation_ledger: { 
      pcr_opportunity_minutes_saved: 0, 
      value_leakage_prevented_zar: 4200, 
      rework_ai_debt_minutes: 2.0, 
      final_status: "blocked_by_human_catch" 
    }
  },
  {
    trace_id: "air-za-003",
    wef_agent_passport: {
      uog_id: "uog-za-claims-03",
      agent_id: "nice_cxone_claims_bot",
      accountable_owner_role: "Claims_Governance_Manager",
      kill_switch_state: "active",
      continuous_reassessment_downgraded: true,
      wef_risk_assessment: { 
        agency: 0.75, impact: 0.70, reach: 0.35, 
        debt_adjusted_wef_risk_score: 0.749, 
        wef_risk_tier: "TIER_3_HIGH_RISK_AGENTIC" 
      }
    },
    organization_context: { org_id: "Test AI", industry: "BPO", geography: "South Africa" },
    execution_chain: [
      { 
        daci_role: "driver", actor_id: "nice_cxone_claims_bot", 
        proposed_action: "approve_medical_claim_payout", 
        gate_status: "ESCALATED_TO_APPROVER",
        model_confidence: 0.94
      },
      { 
        daci_role: "approver", actor_id: "claims_supervisor_02",
        neuroscience_telemetry: { 
          review_duration_seconds: 5, 
          consecutive_review_streak: 17, 
          rubber_stamp_detected: true, 
          vigilance_decrement_alert: true 
        },
        behavioral_telemetry: { 
          decision: "approved_ai_proposal", 
          rationale_tag: "standard_payout" 
        }
      }
    ],
    value_realisation_ledger: { 
      pcr_opportunity_minutes_saved: 4.8, 
      value_leakage_prevented_zar: 0, 
      rework_ai_debt_minutes: 0, 
      final_status: "approved_with_human_oversight" 
    }
  }
];

function renderDashboard(traces) {
  const tbody = document.getElementById("traceTableBody");
  tbody.innerHTML = "";

  let twoWay = 0, oneWay = 0, catches = 0, stamps = 0, fatigues = 0, downgrades = 0, armedKills = 0;
  let pcrMins = 0, leakageZar = 0, reworkMins = 0;
  const hourlyRate = 220.0;
  const hri = 0.619;

  traces.forEach(t => {
    const driver = t.execution_chain[0];
    const approver = t.execution_chain[1];
    const ledger = t.value_realisation_ledger || {};
    const passport = t.wef_agent_passport || {};
    const risk = passport.wef_risk_assessment || {};
    const isOneWay = driver.gate_status === "ESCALATED_TO_APPROVER";

    if (isOneWay) oneWay++; else twoWay++;
    if (passport.continuous_reassessment_downgraded) downgrades++;
    if (passport.kill_switch_state === "active") armedKills++;

    pcrMins += ledger.pcr_opportunity_minutes_saved || 0;
    leakageZar += ledger.value_leakage_prevented_zar || 0;
    reworkMins += ledger.rework_ai_debt_minutes || 0;

    let tierBadge = `<span class="badge badge-success">TIER 1 (${risk.debt_adjusted_wef_risk_score || "0.25"})</span>`;
    if (risk.wef_risk_tier === "TIER_3_HIGH_RISK_AGENTIC") {
      tierBadge = `<span class="badge badge-error">TIER 3 HIGH (${risk.debt_adjusted_wef_risk_score})</span>`;
    } else if (risk.wef_risk_tier === "TIER_2_MODERATE_RISK_SUPERVISED") {
      tierBadge = `<span class="badge badge-warning">TIER 2 MOD (${risk.debt_adjusted_wef_risk_score})</span>`;
    }

    let neuroText = "Autonomous Two-Way Door (No Human Needed)";
    let badgeHtml = `<span class="badge badge-success">AUTONOMOUS</span>`;

    if (approver) {
      const nt = approver.neuroscience_telemetry;
      const bt = approver.behavioral_telemetry;
      if (nt.rubber_stamp_detected) stamps++;
      if (nt.vigilance_decrement_alert) fatigues++;
      if (bt.decision === "override_and_reject_ai") catches++;

      badgeHtml = bt.decision === "override_and_reject_ai"
        ? `<span class="badge badge-info">HUMAN CATCH</span>`
        : `<span class="badge badge-warning">HUMAN APPROVED</span>`;

      neuroText = `${nt.review_duration_seconds}s review • Streak #${nt.consecutive_review_streak}`
        + (nt.rubber_stamp_detected ? `<br><span class="badge badge-error">RUBBER-STAMP</span>` : "")
        + (nt.vigilance_decrement_alert ? ` <span class="badge badge-warning">FATIGUE</span>` : "");
    }

    const valueText = ledger.value_leakage_prevented_zar > 0
      ? `<strong style="color:var(--silk-gold)">R ${ledger.value_leakage_prevented_zar.toFixed(2)} Saved</strong>`
      : `${ledger.pcr_opportunity_minutes_saved} mins PCR`;

    const downgradeTag = passport.continuous_reassessment_downgraded
      ? `<br><span class="badge badge-error">AUTO-DOWNGRADED</span>`
      : `<br><span class="badge badge-purple">PASSPORT VALID</span>`;

    tbody.innerHTML += `
      <tr>
        <td><code>${t.trace_id}</code><br><span style="color:var(--text-muted);font-size:0.75rem">${passport.uog_id || "uog-default"}</span></td>
        <td><strong>${driver.actor_id}</strong><br><span style="color:var(--text-muted);font-size:0.76rem">Owner: ${passport.accountable_owner_role || "Ops_Lead"}</span><br><span style="color:var(--text-muted);font-size:0.75rem">${driver.proposed_action}</span></td>
        <td>${tierBadge}<br><span style="color:var(--text-muted);font-size:0.73rem">A:${risk.agency ?? "-"} I:${risk.impact ?? "-"} R:${risk.reach ?? "-"}</span></td>
        <td>${isOneWay ? "One-Way Door" : "Two-Way Door"}<br>${badgeHtml}</td>
        <td>${neuroText}</td>
        <td>${valueText}${downgradeTag}</td>
      </tr>
    `;
  });

  const stampRate = stamps / Math.max(1, oneWay);
  const integrity = (hri * (1 - stampRate)).toFixed(3);
  const netZar = ((pcrMins / 60) * hourlyRate + leakageZar - (reworkMins / 60) * hourlyRate).toFixed(2);

  document.getElementById("netValueZar").textContent = `R ${Number(netZar).toLocaleString("en-ZA", {minimumFractionDigits: 2})}`;
  document.getElementById("leakageSavedZar").textContent = `R ${leakageZar.toLocaleString("en-ZA", {minimumFractionDigits: 2})}`;
  document.getElementById("pcrMinutes").textContent = `${pcrMins.toFixed(1)} minutes`;
  document.getElementById("integrityScore").textContent = integrity;
  document.getElementById("downgradeCount").textContent = `${downgrades} Unit${downgrades === 1 ? "" : "s"}`;
  document.getElementById("decisionDebtVal").textContent = "0.700 (High)";
  document.getElementById("twoWayCount").textContent = `${twoWay} Cleared`;
  document.getElementById("oneWayCount").textContent = `${oneWay} Escalated`;
  document.getElementById("killSwitchStatus").textContent = `${armedKills}/${traces.length} Armed`;
  document.getElementById("catchesCount").textContent = `${catches} Positive Catch`;
  document.getElementById("reworkMins").textContent = `${reworkMins.toFixed(1)} minutes`;
  document.getElementById("rubberStampCount").textContent = `${stamps} Flagged`;
  document.getElementById("fatigueCount").textContent = `${fatigues} Alert`;
  document.getElementById("hriVal").textContent = "0.619";
}

document.getElementById("traceUpload").addEventListener("change", function(e) {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(evt) {
    try {
      const parsed = JSON.parse(evt.target.result);
      const list = Array.isArray(parsed) ? parsed : [parsed];
      renderDashboard(list);
    } catch (err) {
      alert("Invalid JSON-LD file. Please upload air-trace.jsonld generated by validate_air.py v0.1.");
    }
  };
  reader.readAsText(file);
});

function resetDemo() { 
  renderDashboard(defaultTraces); 
}

// Initialize with demo data
renderDashboard(defaultTraces);

