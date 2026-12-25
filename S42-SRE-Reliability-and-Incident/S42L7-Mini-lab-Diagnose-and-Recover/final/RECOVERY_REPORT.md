# Recovery report: Ask PaddyMaddy v44 (mini-lab)

Prepared by Paddy for the PaddyMaddy service owner. All numbers below come from `doctor.py` and the k6 smoke test.

## What we found (doctor.py on the failing system)
| # | Check | Finding | Kind of failure |
|---|---|---|---|
| 1 | index | `index/kb-index.jsonl` unreadable (JSONDecodeError): the file was cut short | Vector store / pipeline failure |
| 2 | settings | `CACHE_TTL=0` (cache off), `MAX_CONCURRENCY=2` (requests queue), no retry or fallback | Configuration drift |
| 3 | load (after the index fix) | 40 requests: errors 17.5%, p95 8.62 s | Model API failures + queueing |

## What we did
1. Restored the index with `restore_index.py`: the newest backup (2026-11-30 06:00) failed its checksum and was skipped; the 2026-11-29 06:00 backup was restored (6 articles).
2. Set `CACHE_TTL=300`, `MAX_CONCURRENCY=16`, `FALLBACK_MODEL=small` (a same-model retry alone still gave 1.7% errors).
3. Re-ran `doctor.py`: HEALTHY (60 requests: errors 0.0%, p95 1.34 s).
4. k6 smoke test, 10 users for 20 s: 188 requests, 0.00% failed, p95 967 ms: thresholds passed.

## Data lost
Articles edited after 2026-11-29 06:00 are missing from the index: re-run the indexing job and compare the article count with the source.

## Follow-ups
| Action | Why | Owner |
|---|---|---|
| Verify each backup's checksum right after it is written | The newest backup was damaged and nobody knew | Maddy |
| Alert on index article count and on cache hit ratio | Both failed silently | Paddy |
| Keep service settings in Git with a review | CACHE_TTL and MAX_CONCURRENCY changed without a record | Paddy |
| Weekly restore drill | Restore must be boring | Maddy |
