# Modernization strategy

## Options considered (per capability)
| Option | What it means here | When it fits |
|---|---|---|
| Retain | Leave on the mainframe | Stable, rarely changed, cheap to run |
| Rehost / replatform | Run the COBOL on a cloud runtime (e.g. a COBOL runtime on Linux) | Fast exit, little change to the code |
| Refactor (automated) | Convert COBOL to Java with a tool (AWS Transform for mainframe refactor) | Large estates, keep behavior, change the platform |
| Reimagine / rebuild | Re-implement the capability from its business rules as a modern service | Rules change often, the business wants new features |
| Replace | Buy a product | Commodity capability |

Our approach: incremental. Each capability is moved behind a strangler router, proven by characterization tests
and a parallel run, then switched. The mainframe stays the system of record until each switch.

## Choosing the first capability (scored with the client, 1 = poor, 5 = good)
| Capability | Business value | Change frequency | Isolation (few dependencies) | Testability | Risk if wrong (5 = low) | Total |
|---|---|---|---|---|---|---|
| Interest calculation (CBACT04C) | 5 | 5 | 4 | 5 | 3 | 22 |
| Transaction posting (CBTRN02C) | 5 | 3 | 2 | 4 | 2 | 16 |
| Statements (CBSTM03A/B) | 3 | 2 | 3 | 3 | 4 | 15 |
| Account update screen (COACTUPC) | 3 | 3 | 2 | 2 | 3 | 13 |

Interest calculation wins: highest change frequency and pain (F-7), one batch program with five copybooks and
one job step (docs/05-inventory.md), deterministic outputs that characterization tests can lock.

## Plan for the capability
1. Characterization tests on the legacy batch (golden outputs). 2. Rebuild as a Python service. 3. Move its data to
PostgreSQL with reconciliation. 4. Strangler routing + parallel run. 5. Run the same capability through AWS Transform
and compare. 6. Assistant for card-operations staff on the new APIs. 7. Handover.
