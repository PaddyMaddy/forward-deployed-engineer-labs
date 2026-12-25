# Runbook: Ask PaddyMaddy answer quality and availability

Owner: PaddyMaddy FDE team. Dashboard: "Ask PaddyMaddy - SLOs" + "Answer quality". Escalation: on-call FDE, then the customer's service owner.

## 0. First five minutes (every incident)
1. Acknowledge the alert, open an incident channel, name the incident commander (IC) and a scribe.
2. Run `python triage.py incident/metrics.csv incident/deploys.jsonl` (or read the same panels in Grafana).
3. Decide the severity: SEV1 = answers down for everyone; SEV2 = wrong or empty answers for many users; SEV3 = degraded, workaround exists.
4. Post a first status update to the customer within 15 minutes for SEV1/SEV2.

## 1. Retrieval quality drop
Signals: "I don't know" rate and thumbs-down up, latency and 5xx normal (the availability SLO stays green!).
1. Check the deploy log for a retrieval, chunking, embedding or index change in the 15 minutes before the start.
2. Run the smoke eval on the current and the previous release: `python smoke_eval.py --release <id>`.
3. If the previous release passes and the current fails: roll back (`python rollback.py --to <previous> ...`). Mitigate first, debug later.
4. If no release changed: check the indexing pipeline (last successful run, document count) and go to section 3.

## 2. Model API failures (429 rate limiting, 5xx, timeouts)
Signals: provider_429 / 5xx up, p95 latency up, provider status page.
1. Confirm on the provider's status page; check our quota and tokens-per-minute use.
2. Turn on retries with backoff and the fallback model (`RETRIES=2`, `FALLBACK_MODEL=small`), or route to a second region/deployment.
3. Shed non-urgent load (batch jobs) until the provider recovers.

## 3. Vector store or pipeline failure
Signals: vector_p95_ms up or retrieval returns nothing for every question; indexing job failed.
1. Check the vector store health and the last index build; compare document counts with the source.
2. Restore the last good index snapshot (checksum-verified) instead of rebuilding under pressure.

## 4. Close
Confirm the signals are back to baseline for 30 minutes, tell the customer, schedule the postmortem within 5 working days.
