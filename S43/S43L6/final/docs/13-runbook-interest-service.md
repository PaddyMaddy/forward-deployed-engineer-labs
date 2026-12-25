# Runbook: interest service and router (for the client's operations team)

## Start and check
| Task | Command |
|---|---|
| Start the service | `uvicorn service.api:app --port 9961` (container: same command; set CARDOPS_REPO=sql and CARDOPS_DB) |
| Start the router | `uvicorn router.strangler:app --port 9962` |
| Health | `curl http://127.0.0.1:9961/health` returns status ok |
| Which path served a call | response header X-Served-By (new service, legacy INTCALC) |

## Routing changes
Edit router/routing.yaml, then `curl -X POST http://127.0.0.1:9962/admin/reload`.
To roll back the routing to legacy: set mode: legacy and an empty allowlist, then reload; takes effect on the next request.

## Monthly cycle (while the parallel run lasts)
1. Load and reconcile: `python -m migration.load_sql` then `python -m migration.reconcile` (must print RECONCILED).
2. Parallel run: `python tools/parallel_run.py --date <run date>` (must print IDENTICAL).
3. Any difference: stop, keep routing as it is, open a ticket with the diff lines; the legacy batch stays the system of record.

## Failure modes
| Symptom | Likely cause | Action |
|---|---|---|
| reconcile: NOT RECONCILED | extract incomplete, or rate table changed after the load | Re-extract; reload; never patch rows by hand |
| shadow-diffs.jsonl has lines | rates or balances differ between the mainframe and the database | Compare the rate rows; reload; explain every line before going further |
| 404 for a known account | account not migrated yet | Check the extract date; reconcile |
| Interest differs by a cent | someone changed truncation to rounding | Run the characterization tests; BR-1 truncates |

## Interest rules in one line each
Interest per category = balance x annual rate / 1200, truncated to the cent (not rounded). Missing group rate: DEFAULT
group. Rate 0: no transaction. Balance updated with the total interest; cycle credit and debit reset.
