# The Open A.I.R. Protocol (v0.1 draft)
**Machine-Executable Decision Rights, Neuro-Behavioral Guardrails, and Provenance Telemetry for Human-AI Workflows**

*Initiated by _S.I.L.K Intelligence (South Africa) — Built as an open public good for emerging markets and high-accountability enterprises.*

---

## Quickstart

The reference dashboard and synthetic governance trace run locally with no sign-in or external service required.

```powershell
git clone <repository-url>
python -m unittest -v
Start-Process .\dashboard.html
```

> **Sector Benchmarks & Enterprise Support:** Open A.I.R. runs offline with no sign-in required. For calibration updates, regulatory mappings, or commercial licensing, [email S.I.L.K Intelligence](mailto:hello@silkintelligence.tech?subject=Open%20A.I.R.%20Updates%20%26%20Licensing).

---

## Why Open A.I.R. Exists
Most organizations govern AI using static PDF policies that autonomous agents cannot read, while forcing human workers into exhausting "human-in-the-loop" bottlenecks that cause cognitive fatigue, rubber-stamping, and junior skill atrophy.

**The Open A.I.R. Protocol (Alignment, Intelligence, and Reinforcement)** replaces static compliance documents with three interoperable, machine-readable layers:

1. **`air-policy.schema.json` (The Permission Slip):** A standardized JSON Schema defining AI autonomy boundaries using **Bezos One-Way/Two-Way Doors**, **DACI decision rights**, **neuroscience cognitive-load guardrails**, and **behavioral science nudges**.
2. **`air-trace.jsonld` (The Black Box):** A linked-data (`JSON-LD`) provenance log capturing every human and AI step, confidence score, human review latency, and decision outcome for tamper-evident auditing (POPIA, ISO 42001, EU AI Act).
3. **`air-bench` (The Emerging-Market Benchmark):** An open, anonymized evaluation rubric measuring unsupervised delegation risk, rubber-stamp rates, and "judgment gap" exposure across Global South contact centres and SMMEs.

---

## Core Architecture

| Layer | File / Standard | Discipline | Function |
| :--- | :--- | :--- | :--- |
| **1. Policy** | `air-policy.schema.json` | Decision Science (DACI + Bezos Doors) | Separates reversible **Two-Way Doors** (high AI autonomy) from irreversible **One-Way Doors** (mandatory human approval). |
| **2. Guardrails** | Embedded in Policy & Trace | Applied Neuroscience | Tracks human review latency and consecutive review streaks to prevent cognitive overload and automation bias. |
| **3. Nudges** | Embedded in Policy & Trace | Behavioral Science | Enforces rationale capture on high-stakes overrides and frames human catches as positive value-creation KPIs. |
| **4. Provenance** | `air-trace.jsonld` | Open Science / Linked Data | Produces machine-verifiable audit trails across any LLM or CRM workflow (Salesforce, Zendesk, HubSpot, custom agents). |

---

## Repository Structure
* `air-policy.schema.json` — JSON Schema Draft 2020-12 for Open A.I.R. policy v0.1.
* `examples/air-trace-example.jsonld` — Sample provenance trace showing an AI agent escalating a One-Way Door financial dispute to a human Approver.

---

## Regulatory & Standards Crosswalk

| S.I.L.K™ Dimension | NIST SI RMF 2.0 draft function | POPIA / EU AI Act design reference | Open A.I.R. v0.1 mechanism |
| :--- | :--- | :--- | :--- |
| **S — Structure** *(Decision Science)* | Govern / Map | EU AI Act Articles 9 and 14 | Unit of Governance IDs, accountable boundaries, decision doors, DACI ownership, and declared risk context. |
| **I — Integration** *(Technical governance)* | Govern / Manage | POPIA Section 71; EU AI Act Article 12 | Tool boundaries, declared third-party vendor/model/version hashes, observed version comparison, and trace records. |
| **L — Linkages** *(Behavioral science)* | Measure / Manage | POPIA Section 71 representations; EU AI Act Article 12 | Optional appeal/notification declarations, rationale tags, and qualitative workaround-friction notes. |
| **K — Kinetics** *(Human-AI interaction)* | Measure / Manage | EU AI Act Article 14 | Review elapsed-time and consecutive-review telemetry, recorded as operational signals rather than validated cognitive or clinical measures. |

This is an **informative design crosswalk**, not a clause-by-clause conformance
assessment, certification, or legal opinion. NIST's SI RMF 2.0 was published as
a draft on December 9, 2026; the policy enum identifies the draft framework
reference, not achieved alignment. The trace engine records regulatory
assessment as `not_assessed`. POPIA Section 71 applicability and EU AI Act
obligations depend on the actual processing and deployment context.

The workaround-friction field is an Open A.I.R. qualitative telemetry choice.
Anthropic's Enterprise AI Transformation Guide discusses governance,
stakeholder alignment, pilots, and training; it does not prescribe this field
or a compliance control.

References: [NIST AI RMF Resource Center](https://airc.nist.gov/airmf-resources/airmf/)
([SI RMF 2.0 draft](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.2400-101.ipd.pdf)),
[POPIA Section 71](https://popia.co.za/section-71-automated-decision-making/),
[EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj), and
[Anthropic Enterprise AI Transformation Guide](https://resources.anthropic.com/enterprise-ai-transformation-guide).

## Local CRM governance gate (demo)

`crm_webhook_server.py` exposes an authenticated gate for normalized
events from any CRM or automation bridge. This is a **fail-closed demo**: every
request is held, including two-way-door requests. It uses the engine's example
baseline unless `SILK_Enterprise_Debt_Export.csv` is available. Use synthetic
ticket data only.

In PowerShell, generate three different random values and start the receiver:

```powershell
$env:AIR_API_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:AIR_APPROVER_API_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:AIR_SIGNING_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python crm_webhook_server.py
```

In another PowerShell terminal, set the same three environment variables
securely. `AIR_SIGNING_KEY` stays server-side and is not sent to the CRM.
Do not put any key in source files or share the approver/signing keys with the CRM.
The server listens only on `127.0.0.1:8000`. For a public demo, run
`cloudflared tunnel --url http://localhost:8000` separately and replace the
local URL below with the HTTPS URL displayed by Cloudflare. A quick tunnel is
publicly reachable: it sends requests through Cloudflare and does not provide
access control by itself.

Send a normalized event, with a unique, stable `event_id` for retries:

```powershell
$base = 'http://127.0.0.1:8000'
$workflowHeaders = @{ 'X-AIR-API-Key' = $env:AIR_API_KEY }
$approverHeaders = @{ 'X-AIR-API-Key' = $env:AIR_APPROVER_API_KEY }
$event = @{
  event_id = 'demo-event-001'; ticket_id = 'demo-ticket-001'
  agent_id = 'demo-agent'; proposed_action = 'cancel_and_refund'
  door_type = 'one_way_door'; model_confidence = 0.89
  currency = 'ZAR'; financial_exposure_amount = 4200
} | ConvertTo-Json
$gate = Invoke-RestMethod "$base/evaluate" -Method Post -Headers $workflowHeaders -ContentType 'application/json' -Body $event
$gate
```

`POST /evaluate` returns `HOLD_FOR_HUMAN_APPROVAL`, a `trace_id`, and relative
review and status endpoints. Adapt the CRM payload into the fields above; raw
ticket descriptions, customer names and other unexpected fields are rejected.
Identifiers contain only letters, digits, `_`, `-`, `.` and `:`. Optional
`agency_score`, `impact_score` and `reach_score` are numbers from 0 to 1;
unknown dimensions default conservatively to 1. Confidence must be between
0 and 1. Do not put personal information into identifiers. Optional
`third_party_vendor`, `model_name`, expected/observed model-version hashes,
`linguistic_context`, redress declarations, and `workaround_friction_log` are
recorded as supplied, not independently verified. Version drift or an
incomplete configured comparison escalates the engine result. Friction notes
must be synthetic and contain no personal or customer data. Currency must
match `air-config.json`; monetary values and thresholds are not FX-converted.

An event can also declare `authorized_by_executive_role` and, optionally,
`authorization_timestamp` (a timezone-aware date-time). These are unverified
input, not evidence that an executive granted authority. If absent, the passport
shows authorization as not recorded; it does not assume a role. The policy
schema requires a declared executive role for new policy documents, so existing
policies need that field added before validation.

The shared `air-config.json` sets `value_realisation.currency` (default `ZAR`),
`value_realisation.hourly_fully_loaded_cost` (default `220.0`), and the
currency-denominated `governance_parameters.max_autonomous_amount`. Use
three-letter uppercase ISO 4217 currency codes. The dashboard can format
loaded values using a selected code and hourly rate; choose a code matching
the trace amounts because the dashboard does not perform currency conversion.

The supervisor starts the review and then approves or rejects using the
**separate approver key**:

```powershell
$review = @{ trace_id = $gate.trace_id; approver_id = 'supervisor-001' }
Invoke-RestMethod "$base/review/start" -Method Post -Headers $approverHeaders -ContentType 'application/json' -Body ($review | ConvertTo-Json)
# Review the ticket in the CRM, then choose 'approve' or 'reject':
$decision = @{ trace_id = $gate.trace_id; approver_id = 'supervisor-001'; decision = 'approve' }
Invoke-RestMethod "$base/approve" -Method Post -Headers $approverHeaders -ContentType 'application/json' -Body ($decision | ConvertTo-Json)
```

For a rejection, a pending incident entry is created automatically. The reviewer
can include both `lesson_learned` and `control_adjustment` in the rejection
request, or submit both afterward using the approver key:

```powershell
$learning = @{ trace_id = $gate.trace_id; approver_id = 'supervisor-001'; lesson_learned = 'Synthetic lesson'; control_adjustment = 'Synthetic adjustment' }
Invoke-RestMethod "$base/learning" -Method Post -Headers $approverHeaders -ContentType 'application/json' -Body ($learning | ConvertTo-Json)
```

The claimed reviewer must match the rejection reviewer, although the shared key
does not authenticate individual identities. Notes are limited to 500 characters
each; use synthetic data only. Logged lessons and adjustments are declarations,
not proof that controls were changed. Repeating the same learning request is
idempotent; conflicting entries return HTTP 409. Pending entries appear in the
passport but not its completed learning log.

The recorded elapsed time is the wall-clock interval from starting review to
decision; it is not proof of active attention. The shared approver key does not
verify the claimed supervisor identity. A repeated identical request is
idempotent; reusing an event ID for a different payload returns HTTP 409.
Conflicting or unstarted reviews cannot be approved. The workflow can poll
`POST /status` with `{"trace_id":"..."}` and the workflow key.

The v0.1 gateway requires a separate `AIR_SIGNING_KEY`. It HMAC-signs append-only
state transitions and hash-chains their JSON payloads. The dashboard checks
SHA-256 links in-browser, but cannot verify the HMAC without a verifier: do not
expose the signing key to the browser. HMAC signatures do not by themselves
provide external anchoring or proof against an operator who can replace both
records and the key. Keep the key in a managed secret store and back up the
ledger independently.

Normalized `evaluate` requests may declare `enforcement_mode` as
`active_enforced` or `shadow_calibration`. Shadow events return
`SHADOW_PASS_OBSERVED` and record what the active gate would have decided; this
must not be interpreted as proof that a real CRM action was permitted or
executed. Optional `request_timestamp` or `X-AIR-Timestamp` values are rejected
outside the 30-second replay window. Older v0.1 clients without provenance
remain readable, but the v0.1 live server writes signed transitions.

Runtime data-provenance fields are optional: `dataset_version_id`,
`source_system_uri`, and `last_cleaned_timestamp`. These are attached as
declared provenance context to the signed trace; the gateway does not retrieve
or validate the upstream dataset. Stage 0 can additionally record a
shadow-AI/vendor inventory, its evidence hash, workforce override protection,
TEVV/red-team declarations, and role-threat mitigation.

The v0.1 guardrail evaluator also records source grounding, toxic/policy
deviation scores, supervisor independence, workflow step inflation,
human-to-human coordination, outcome-to-artifact efficiency, infrastructure
provisioning blocks, task/tool boundary checks, memory-write restrictions, and
goal alignment. It also applies five fail-closed control invariants for
multi-agent and high-risk execution:

- `ESCALATION_DOWNGRADE_BLOCKED`: a held or One-Way Door ticket cannot later be
  downgraded to a Two-Way Door or have human escalation suppressed.
- `SUB_AGENT_SPAWN_DEPTH_EXCEEDED`: child-agent spawning is denied unless the
  configured depth is explicitly authorized; the default depth is zero.
- `PERMISSION_TOKEN_BINDING_MISMATCH`: temporary permissions remain bound to
  the issuing `agent_id` and `task_id`.
- `RAW_ALERT_SUMMARIZATION_COLLAPSE_BLOCKED`: AI-generated summaries cannot
  omit raw risk flags from the reviewer response.
- `STATE_DIFF_APPROVAL_MISMATCH`: reconciliation compares the approved state
  diff with the observed external state diff and recommends the kill switch for
  an unexpected mutation.
- `TELEPHONE_GAME_SCOPE_CREEP_DETECTED`: multi-agent handoffs cannot widen the
  initial tool allowlist, mutate the parent goal or exceed the server's maximum
  handoff depth.

A guarded human approval requires explicit doubt acknowledgement and
substantive counter-hypothesis review. These are deterministic policy checks,
not independent model verification or legal compliance.

Enforcement mode and policy thresholds are trusted server configuration, not
caller-controlled request fields. `/evaluate` rejects client attempts to set
`enforcement_mode`, `minimum_grounding_score`,
`flag_rubber_stamp_supervisor_ms` or `memory_write_restricted`. Start the
gateway with `--config air-config.json`; operator-controlled settings select
active or Shadow Mode and the local guardrail thresholds.

**The CRM must be configured to pause before taking action**, and to resume only
when `/status` returns `APPROVED`. A `REJECTED` decision must block it. Treat
timeouts, unavailable services, non-200 responses and all other states as hold.
This server neither freezes nor executes CRM actions, pushes decisions to the
CRM, verifies legal compliance, nor authenticates individual reviewers.
Approval is permission to proceed, not evidence that the action occurred.

Records are atomically saved to `air-trace-output.jsonld` as append-only signed
state transitions alongside legacy unsigned records. The server uses a
thread-safe store but remains single-process demo software; do not run multiple
writers against the same file. Running `python .\validate_air.py` creates one
synthetic Zendesk-shaped sample in `air-trace-sample-output.jsonld`; it does
not overwrite the live gate trace. A file-open
dashboard does not automatically refresh when the file changes.
When served over HTTP(S), `dashboard.html` attempts to load an adjacent
`air-trace-output.jsonld`; when opened as a local file, use its upload control.
It can show all records, live CRM gate records, or simulated baseline records;
loading a file never changes its contents. Reload after new gate activity. The current
Zendesk test payload uses illustrative action and confidence values; the
dashboard does not stop actions or establish compliance.
Both keys grant powerful access; use unique random keys, restrict distribution,
stop the tunnel after the demo, and do not treat this as production security.

The engine summary includes `containment_telemetry` based on its recorded trace
outcomes, including pending and unknown outcomes. Percentages use all recorded
tasks as the denominator and are `null` when there are no tasks. The human
supervised rate includes approved, blocked and pending reviews. The dashboard
calculates its split from the currently selected trace records: CRM approvals
and rejections are recorded decisions, not verified execution or interception.
These figures do not prove containment, door classification, or absence of
unauthorized actions. The gate persists traces separately from an engine
instance; its outcomes are reflected in the dashboard when those traces load,
not in an unrelated engine summary.

Run the complete local suite with `python -m unittest -v`. The hardening
regressions are covered in `test_containment_locks.py`,
`test_alert_and_state_integrity.py` and
`test_telephone_game_and_client_trust.py`; run `python verify_release.py` for
the full release, integrity, secret-scan, static-analysis and
dashboard-hardening gates. The same command runs in
`.github/workflows/verify.yml` for pushes and pull requests.

### Executive full-lifecycle PDF

Generate the two-page executive scorecard from the current live trace:

```powershell
& '.\.venv\Scripts\python.exe' generate_full_lifecycle_report.py
```

To select a specific trace or output path:

```powershell
& '.\.venv\Scripts\python.exe' generate_full_lifecycle_report.py `
  --input air-trace-sample-output.jsonld `
  --output Open_AIR_v01_Full_Lifecycle_Performance_Report.pdf
```

The report derives its values from loaded records; missing fields remain
“Not recorded” rather than becoming zero. It collapses signed append-only
transitions to the latest state for executive counts while checking the full
ledger for hash-link continuity. Run it in the configured project environment
with the `reportlab` dependency installed.

### v0.1 pre-deployment and multi-agent telemetry

The schema optionally accepts `pre_deployment_readiness_gate` for Stage 0
business-fit, data-readiness, recourse and vendor-transparency declarations.
`evaluate_pre_deployment_readiness()` returns
`GO_APPROVED_FOR_DEPLOYMENT`, `CONDITIONAL_SANDBOX_ONLY`, or
`NO_GO_REMEDIATE_FIRST`. These are recorded governance outcomes, not proof of
legal compliance or deployment safety.

`evaluate_multi_agent_workflow()` evaluates optional fleet-run records for
worker, junior, supervisor and manager agents. It records total/idle agents,
idle time, event counts, substantive-versus-ceremonial messages, permission
checks per verified outcome, sub-agent spawning and zero-value pass-through
hops. The default limits (10% ceremonial chatter, 5 permission checks per
outcome, and 15 agents per human manager) are configurable operational
parameters, not validated universal benchmarks. Zero-message or zero-outcome
ratios are `null`; the code does not invent a denominator of one.

The dashboard displays this telemetry only when a loaded trace contains
`multi_agent_orchestration`, and old v0.1 records remain unchanged. Stage 0
information is similarly shown only from a
`pre_deployment_readiness_gate` record.

---

## License & Stewardship

Copyright © 2026 **Buhle Rachel Miya-Mabaso**. Originated by Buhle Rachel
Miya-Mabaso and developed through **S.I.L.K Intelligence**.

Open A.I.R. Protocol v0.1.0 uses an artifact-specific licensing model:

1. **Specifications, schemas and vocabularies — Apache License 2.0:** The
   policy/schema and JSON-LD specification artifacts, interface definitions,
   and informative taxonomy crosswalks may be implemented in proprietary or
   open-source products while preserving Apache 2.0 attribution notices.
2. **Reference runtime and Command Centre — AGPL-3.0-or-later:** The Python
   gateway/guardrail engine, test suite and `dashboard.html` remain under the
   GNU Affero General Public License v3.0. Modified network-deployed versions
   must provide the Corresponding Source. The root `LICENSE` contains the
   complete, unmodified AGPL-3.0 text.
3. **Commercial enterprise option:** Proprietary embedding of the AGPL runtime,
   enterprise support, calibration, custom adapters and related services require
   a separate written agreement. Contact **insights@silkintelligence.tech**.

See `LICENSING.md` for the complete artifact map, third-party attribution and
trademark notice. See `NOTICE` and `LICENSE-COMMERCIAL.md` for attribution and
the commercial enterprise option. MIT AI Risk Repository mappings are
informative and separately attributed under CC BY 4.0.

