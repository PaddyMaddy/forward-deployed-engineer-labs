# Cutover and rollback runbook: customer master (legacy.custmast -> crm.customer)

Owner: Paddy (migration lead). Approver: Maddy (service owner). Rehearse it at least once on a copy.

## Before the cutover day
1. CDC running for at least two weeks; consumer lag near zero; daily `python -m validate.reconcile` green.
2. Parallel run of the reading services green at 100% for 7 days.
3. Rollback rehearsed: reverse sync (crm.customer -> legacy.custmast) tested on a copy.

## Cutover (target: 30 minutes, at the quietest hour)
| Step | Action | Check | Go / no-go |
|---|---|---|---|
| 1 | Announce the freeze; put the legacy write screens in read-only mode | no INSERT/UPDATE on legacy.custmast for 2 minutes (pg_stat_user_tables) | go |
| 2 | Let CDC drain | consumer lag = 0 (`kafka-consumer-groups.sh --describe --group crm-sync`) | go |
| 3 | Final reconcile | `python -m validate.reconcile` exits 0 | no-go if not 0 |
| 4 | Switch writes: gateway flag `customers-write-new` = 100% | smoke test: create and update one sample customer | go |
| 5 | Start reverse sync (new -> legacy) for the systems that still read legacy | reverse lag = 0 | go |
| 6 | Unfreeze; watch errors and business KPIs for 2 hours | error rate at baseline | done |

## Rollback (any time in the first 2 hours, or later while reverse sync runs)
1. Gateway flag back to 0% (writes go to legacy again) - one config change, no deploy.
2. Reverse sync has kept legacy up to date; reconcile legacy against crm in reverse direction.
3. Stop the forward consumer only after the reconcile is green; keep the Debezium slot until the decision is final
   (drop it later: an idle replication slot keeps WAL on the legacy server).
