# Data migration, strangler routing and cutover plan (interest capability)

## Data
| Source (VSAM KSDS / sequential) | Copybook | Target table (PostgreSQL) | Key |
|---|---|---|---|
| ACCTDATA | PMACCT | account | acct_id |
| TCATBAL | PMTCBAL | category_balance | acct_id, type_cd, cat_cd (the KSDS key) |
| DISCGRP | PMDISGRP | disclosure_group | group_id, type_cd, cat_cd |

Conversion follows the copybooks (`migration/copybook.py`): zoned decimals with sign overpunch, packed decimals
(COMP-3) where a file has them, text trimmed. Money is NUMERIC, never float. EBCDIC files are converted to ASCII
with the code page agreed with the batch team (usually IBM-037) before this step.

## Reconciliation (signed by the batch lead before every cutover rehearsal)
`python -m migration.reconcile`: record counts, control totals of every money column, and a SHA-256 hash per record by key.
Any missing, extra or changed record blocks the cutover.

## Routing stages (router/routing.yaml)
| Stage | Mode | Exit criterion |
|---|---|---|
| 1 | shadow | 2 full cycles, 0 unexplained differences in out/shadow-diffs.jsonl |
| 2 | canary 25% (+ pilot allowlist) | 1 cycle, card-ops lead sign-off, no customer complaints |
| 3 | new (legacy kept warm) | 1 cycle; then the legacy job is disabled, not deleted |

Rollback at any stage: set `mode: legacy` and an empty allowlist, then POST /admin/reload; takes effect on the next request.

## Parallel run (tools/parallel_run.py)
Same input cycle through both sides; outputs compared field by field (timestamps masked). Result on the lab cycle:
IDENTICAL, 10 transactions, total interest 281.58, 7 accounts updated.
