# Handover pack: interest capability (Harbor Card Services, sample client)

| Item | Where | Owner after handover |
|---|---|---|
| Engagement brief, discovery, RACI | docs/01 to docs/04 | Head of Card Operations |
| Inventory and business rules | docs/05, docs/06 | COBOL developer + new service owner |
| Strategy and decisions (ADR-001) | docs/07, docs/08 | Architecture board |
| Test strategy and golden files | docs/09, tests/ | New service owner |
| Data migration, routing, cutover plan | docs/10, migration/, router/ | Batch lead |
| AWS Transform comparison | docs/11, transform/ | Architecture board |
| Runbook | docs/13 | Operations |
| Assistant design, evals | docs/14, assistant/ | Card-operations lead (users) + service owner |

## State at handover
- Characterization: 10 golden transactions; Python service identical to the legacy batch (timestamps masked).
- Data: 3 tables migrated, reconciled by count, control total and record hash.
- Routing: shadow mode; parallel run IDENTICAL on the lab cycle. Production: 2 shadow cycles still to run.
- Assistant: 9/9 evals pass; read-only by design.

## Open items
| Id | Item | Owner | Due |
|---|---|---|---|
| H-1 | Q-2: is truncation a policy? If not, change BR-1 with a versioned rule and new golden files | Risk and compliance | next rate review |
| H-2 | Fees (BR-6) are a stub in the legacy code: decide whether the new service should implement them | Head of Card Operations | Q1 |
| H-3 | Next capability: transaction posting (CBTRN02C), score 16 (docs/07) | Architecture board | next engagement |

## Acceptance
Signed by the Head of Card Operations (sample client) when H-1 has an owner and two production shadow cycles are clean.
