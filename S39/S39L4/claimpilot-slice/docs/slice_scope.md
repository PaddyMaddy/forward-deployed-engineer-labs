# The thin vertical slice (deployment sprint, Feb 22-26, 2027)

**Goal:** one real path through every layer, on CMH's systems, before widening: mailbox -> extraction -> PolicyAdmin ->
rules -> CoreClaims, with identity, audit and telemetry; review for everything doubtful.

| Layer | In the slice | Left for later |
|---|---|---|
| Channel | Claims mailbox (text after OCR) | Mailroom scans, portal |
| Extraction | Rule extractor fallback in the lab; the contracted model in CMH test | Escalation tuning |
| Data | PolicyAdmin lookups; masked past claims | Employer rider documents (BR-11 routes them to people) |
| Integration | CoreClaims SOAP with idempotency; retries | Circuit breaker + parking queue |
| Identity | Entra ID tokens and app roles | Conditional access policies (CMH IT) |
| People | Review queue and decisions | Field-beside-page screen (sprint 4) |
| Operations | JSON logs, counters, kill switch | Dashboards and alerts in Azure Monitor |

Why a slice first: it exposes the enterprise blockers (access, network, credentials, interface surprises) in week one,
when they are cheap to fix, and gives users something real to react to.
