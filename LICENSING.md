# Licensing & Third-Party Attribution — Open A.I.R. Protocol (v0.1.0)

Copyright © 2026 **_S.I.L.K Intelligence**
(insights@silkintelligence.tech).

The Open A.I.R. Protocol v0.1 uses an artifact-specific licensing model. The
open specification is licensed to encourage interoperable implementations,
while the reference network/runtime software is kept under AGPL-3.0
copyleft.

## 1. Dual open-source licensing structure

### A. Protocol specifications, schemas and vocabularies — Apache License 2.0

The following specification artifacts are licensed under the
[Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0):

- `air-policy.schema.json` and public-sector schema definitions
- `air-trace-sample-output.jsonld`, `examples air-trace-example.jsonld`, and
  example/public JSON-LD governance vocabularies
- Informative regulatory and risk-taxonomy crosswalk definitions
- Client-side webhook payload schemas and integration interface definitions

Developers, enterprises, researchers, standards bodies and other implementers
may use, implement, distribute and build proprietary or open-source
integrations against these specification artifacts without copyleft
obligations, provided the applicable attribution, copyright and Apache 2.0
notices are preserved.

### B. Reference runtime gateway, guardrail engine and command centre — GNU AGPL-3.0

The following reference software implementations are licensed under the
GNU Affero General Public License, Version 3.0 (AGPL-3.0). The root
`LICENSE` contains the complete, unmodified AGPL-3.0 text:

- `crm_webhook_server.py`
- `air_v04_guardrails.py` and `validate_air.py`
- `dashboard.html`
- `verify_release.py` and associated `test_*.py` suites

The implementation filenames retaining `v04` are compatibility names only;
their release-facing protocol metadata remains v0.1.0.

You may run, inspect, modify and self-host the reference implementation under
AGPL-3.0. If you modify it and make the modified version available to users
over a network, including as a hosted SaaS or internal multi-tenant service,
the complete Corresponding Source of that modified version must be made
available under AGPL-3.0 as required by the license.

## 2. Commercial enterprise licensing

Organizations that wish to:

- Embed or distribute the Open A.I.R. runtime engine or Command Centre inside
  proprietary commercial products or hosted SaaS offerings without AGPL-3.0
  source-disclosure obligations, or
- Obtain enterprise support SLAs, sector calibration benchmarks, custom
  CRM/CCaaS adapters, or formal readiness certification services

may acquire a separate Commercial Enterprise License from _S.I.L.K
Intelligence.

Commercial licensing inquiries: **insights@silkintelligence.tech**

## 3. Third-party taxonomy and standards attribution

### MIT AI Risk Repository — CC BY 4.0

Risk-domain identifiers and informative crosswalks in
`air_v04_guardrails.py` and `air-policy.schema.json`, including MIT-D1 through
MIT-D7, reference the MIT AI Risk Repository:

- **Source:** Slattery, P., Saeri, A. K., Grundy, E. A. C., Graham, J.,
  Noetel, M., Uuk, R., Dao, J., Pourfarzaneh, S., & Thompson, N. (2024/2026),
  *The AI Risk Repository: A Comprehensive Meta-Review, Database, and Taxonomy
  of Risks From Artificial Intelligence*. Massachusetts Institute of
  Technology.
- **License:** [Creative Commons Attribution 4.0 International (CC BY
  4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Scope disclaimer:** The mappings are informative and do not imply
  endorsement by MIT, legal compliance, regulatory approval, or third-party
  certification.

### Regulatory and standards references

References to NIST SI RMF 2.0 (NIST SP 2400-101.IPD), South Africa's
Protection of Personal Information Act (POPIA), the EU Artificial Intelligence
Act, ISO/IEC 42001, and PMI CPMAI are governance traceability design mappings.
They do not constitute legal advice, formal accreditation or a determination
of compliance.

## 4. Trademarks

_S.I.L.K, _S.I.L.K Intelligence, _S.I.L.K A.I.R.™, and Open A.I.R.
Protocol™ are trademarks of _S.I.L.K.

Neither Apache 2.0, AGPL-3.0, nor any third-party attribution license grants
permission to use these trademarks or trade names to endorse or promote
derivative products without prior written permission.
