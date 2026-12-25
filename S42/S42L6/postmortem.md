# Postmortem: INC-2026-1130 "I don't know" answers after release v43

Status: reviewed. Blameless.

| Field | Value |
|---|---|
| Severity | SEV2 (wrong or empty answers for many users; service up) |
| Duration | 09:42 to 10:58 UTC (76 minutes) |
| Detected by | Customer service owner (Maddy) at 10:20; no alert fired |
| Time to detect / time to mitigate | 38 min / 38 min after detection |
| Customer impact | About 2,723 extra "I don't know" answers out of 12,033 requests (triage.py estimate) |
| Error budget used | Availability SLO: none (quality failures return HTTP 200). That gap is the main finding. |

## Summary
Release v43 changed retrieval (bigger chunks, a stricter score threshold, titles no longer indexed). Questions phrased like
article titles stopped matching and the assistant answered "I don't know" for about half of them. Rolling back to v42 restored
answers. A separate, unrelated model-provider rate-limiting episode (10:05-10:12) briefly raised latency and 5xx at the same time
and slowed the diagnosis.

## Timeline (UTC)
| Time | Event |
|---|---|
| 09:42 | v43 deployed (retrieval change). Smoke eval was not part of the pipeline. |
| 09:42 | "I don't know" rate rises from about 3% to about 47% |
| 10:05-10:12 | Model provider rate limiting: provider_429, p95 2.8 s, 5xx 4% (fast-burn alert did not fire: too short) |
| 10:20 | Maddy reports empty answers to the FDE on call |
| 10:31 | triage.py: retrieval quality drop starting 09:42, suspect v43; provider episode separate |
| 10:52 | smoke_eval: v43 hit rate 50% (FAIL), v42 100% (PASS) |
| 10:58 | rollback.py --to v42; signals back to baseline by 11:05 |

## Root cause and contributing factors
- Root cause: the v43 retrieval settings drop the article titles from the index and require 3 matching terms; short questions match the title, not the body.
- Contributing: no quality SLI or alert (only availability and latency); no smoke eval gate in the deployment pipeline; two problems overlapping.

## What went well / badly / lucky
- Well: triage separated the two problems quickly; rollback was one command with an audit entry.
- Badly: detection came from the customer, 38 minutes after impact started.
- Lucky: the provider episode was short; a longer one would have exhausted the latency budget too.

## Action items
| # | Action | Type | Owner | Due |
|---|---|---|---|---|
| 1 | Add an answer-quality SLI ("I don't know" rate < 10% per 30 min) with a burn-rate alert | detect | Paddy | 2026-12-05 |
| 2 | Run smoke_eval.py in the deployment pipeline; block a release under 90% | prevent | Maddy | 2026-12-03 |
| 3 | Turn on RETRIES=2 and FALLBACK_MODEL=small for provider errors | mitigate | Paddy | 2026-12-02 |
| 4 | Canary new retrieval settings to 5% of traffic for 30 minutes before full rollout | prevent | Maddy | 2026-12-12 |
