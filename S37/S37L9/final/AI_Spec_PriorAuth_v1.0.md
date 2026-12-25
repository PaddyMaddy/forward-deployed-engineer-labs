# AI Technical Specification: PriorAuth on ClaimPilot (v1.0)

## 1. Task
Extract the PA fields (DR-01) from the request form, service codes and clinical notes; produce a reviewer summary
(diagnosis, requested service, clinical findings) with page references. No recommendation, no determination.

## 2. Model selection
| Candidate | Critical-field accuracy (200-request golden set, sample) | Cost per request | Decision |
|---|---|---|---|
| claude-haiku-5-5 | 94.8% | USD 0.0021 | Primary for extraction |
| claude-sonnet-5-5 | 97.2% | USD 0.042 | Escalation (handwritten notes); summaries |

## 3. Prompt design
`extract_priorauth@1.0.0` and `summarize_priorauth@1.0.0`; documents wrapped as data; summary prompt forbids recommendations
and requires a page number for every statement.

## 4. Confidence
Minimum of model confidence, value-on-page check, format check (CPT/HCPCS, ICD-10-CM, NPI) and cross-field checks (as ClaimPilot).

## 5. Escalation and fallbacks
Escalate to claude-sonnet-5-5 when a critical field is below 0.90; on failure, flag for the coordinator; the summary is
optional for the reviewer and never blocks the request.

## 6. Retrieval
The PA-required list and the gold-card table come from data (PolicyAdmin), not from retrieval; no RAG in this scope.

## 7. Tools and agents
No tools; no write access; deterministic code creates the UM case.

## 8. Evaluation strategy
Golden set of 200 requests labeled by clinical reviewers; gate: critical-field accuracy of the system (primary model plus escalation) at least 95%; PA-list
rule: 100% of 50 targeted cases correct; summaries: at least 90% of statements have a correct page reference and
0% contain a recommendation (nurse review of 50 summaries).

## 9. Privacy and safety
PHI stays in US regions under the BAA; minimum necessary; no PHI in logs; summaries labeled "AI summary, check the pages".

## 10. Monitoring
Clock per request, escalation rate, coordinator override rate, reviewer thumbs-down on summaries.
