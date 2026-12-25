# Productization memo: enterprise connector pagination and retries

To: PaddyMaddy product lead · From: Paddy (FDE) · Date: 2026-11-30 · Decision needed by: 2026-12-12 planning

## 1. The ask
Build the ServiceNow and SAP OData pagination, retry and incremental-sync logic into our connector SDK once, instead of
re-writing it on every engagement.

## 2. Evidence from the field (find_candidates.py on 15 logged workarounds, 3 engagements)
| Workaround ids | Clients | Hours spent | What we built each time |
|---|---|---|---|
| W01, W05, W06, W10 | Acme Retail, Nordic Parts, Harbor Health (sample clients) | 47 | Offset or skiptoken pagers, backoff on HTTP 429, date filters for incremental loads |

Same pattern, three clients, four rebuilds, the highest score (15.7). The other two PRODUCTIZE themes (SSO 13.5, evals 7.2)
get their own memos; this one goes first because every later feature (evals, assistants) reads data through these connectors.

## 3. Proposed capability
- Does: ServiceNow Table API paging (sysparm_limit / sysparm_offset with X-Total-Count), SAP OData v2/v4 paging ($skiptoken,
  @odata.nextLink), exponential backoff with jitter on 429/503 honouring Retry-After, incremental sync by sys_updated_on /
  LastChangeDateTime, per-tenant rate limits.
- Does not: business-specific mapping (stays in the engagement), write-back to SAP (separate decision, approvals needed).

## 4. Score and confidence
reach 3 clients x impact 15.7 h per client x confidence 1.0 (3+ clients) / effort 3 weeks = 15.7.
Effort is the team's estimate; confidence is high because the code already exists three times and can be consolidated.

## 5. Discard or keep as field notes
- DISCARD: W13 fax-queue conversion (one client, one-off format). Kept in the field-notes log only.
- WATCH: cost/latency telemetry (2 clients, 4.4) and PDF header/footer cleaning (2 clients, 2.1). Re-score after the next two engagements.

## 6. Risks and open questions
- SAP sandbox APIs are read-only: the write path must be designed but tested only against mocks.
- Rate limits differ per client instance: limits must be configuration, not code.

## 7. Success metrics
- Leading: next engagement integrates ServiceNow + SAP reads in under 2 days (today 10-14 hours of custom code each).
- Lagging: zero pagination or 429 incidents in the first 90 days on new engagements; hours logged against "integration" workarounds fall by 75%.

## 8. Next step and owner
Paddy writes the SDK design note by 2026-12-05; Maddy reviews with the product lead; build in the January cycle.
Field signal to research: assistants fail most when retrieval misses titles and abbreviations; we will share the eval sets (W03, W07, W12).
