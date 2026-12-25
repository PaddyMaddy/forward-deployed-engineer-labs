# Technical Design Document: PriorAuth on ClaimPilot v1.0

## 1. Architecture
Runs on the ClaimPilot platform: same `api`, `worker` and `adapters` deployables; a new PA queue; a coordinator
view and a reviewer summary panel in the workbench.

## 2. Data flows
PA mailbox (Graph) -> worker: classify, OCR, extract (prompt `extract_priorauth@1.0.0`) -> PolicyAdmin lookups -> rules ->
route (request for information / coordinator / straight to CoreClaims) -> CoreClaims UM SOAP -> reviewer queue; summary
generated after creation; clock events to the dashboard.

## 3. Validation and business rules
| Rule | Check | On failure |
|---|---|---|
| PA-01 | Mandatory items: request form, service codes, diagnosis codes, clinical notes | request information |
| PA-02 | Coverage active and member matches (member ID + date of birth) | flag |
| PA-03 | Service code on the PA-required list of the member's plan (list version recorded) | flag "PA not required" |
| PA-04 | Requesting NPI valid (check digit) and gold-carded for the service | flag "gold card" |
| PA-05 | Every critical field confidence at least 0.90 | flag |

## 4. Exceptions
Expedited requests that arrive with partial information: create the UM case with a "partial" flag and request the rest in
parallel; the clock never pauses for ClaimPilot work.

## 5. Integrations
Graph (PA mailbox), PolicyAdmin REST (eligibility, PA-required list, gold-card table), CoreClaims UM SOAP (external
reference = ClaimPilot id; retries and circuit breaker as ClaimPilot), ServiceNow incidents.

## 6. Authentication and authorization
Entra ID; new app roles `coordinator` (verify flagged fields, kill switch: no) and `clinical_reviewer` (summary, no edit);
`intake_lead` adds the kill switch and clock alerts.

## 7. Audit
Every extracted value, rule result, request for information, summary and clock alert is an audit event with model and
prompt versions.

## 8. Traceability
`trace_matrix.csv` maps FR-01..FR-09 to these sections and the acceptance criteria.
