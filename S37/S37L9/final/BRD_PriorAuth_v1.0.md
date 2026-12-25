# Business Requirements Document: PriorAuth on ClaimPilot

## 0. Document control
| Version | Date | Status | Author | Approvers |
|---|---|---|---|---|
| 1.0 | 2027-05-03 | Approved | Maddy (PaddyMaddy) | Taylor Brooks (sample), Dr. Morgan Hayes (sample), Alex Rivera (sample) |

## 1. Executive summary
Expedited prior authorization decisions take a median of 38 hours (p90 65.9) against CMH's 24-hour target; 12.0% are
decided within 24 hours, and 3.0% (9 of 300) pass the 72-hour limit for expedited requests. PriorAuth on ClaimPilot extracts and checks requests on arrival, asks providers for missing information
at once, and gives clinical reviewers complete, checked files. Clinicians keep every determination.

## 2. Business problem
Coordinators read, check and retype each request (11.0 minutes); 35% wait for a request for information; PA-required
checks rely on a printed 2025 list; gold-card status lives in one coordinator's spreadsheet; no one sees the clock per request.

## 3. Objectives and success metrics
| Objective | Metric | Baseline | Target |
|---|---|---|---|
| Meet the 24-hour expedited target | Expedited decisions within 24 hours | 12.0% | 80% |
| Less coordinator work | Touch time per request | 11.0 min | 3.5 min |
| Fewer waits | Requests waiting for information | 35% | 20% |

## 4. Scope
### In scope
PA requests from network providers in Colorado (sample pilot) arriving in the PA mailbox, extraction, rules, requests for
information, UM case creation in CoreClaims, reviewer summary with page references, the decision clock.
### Out of scope
Automatic approval or denial, concurrent review, claims (ClaimPilot), the FHIR Prior Authorization API (separate CMS-0057-F project).

## 5. Stakeholders and users
Intake coordinators (30), clinical reviewers (12 nurses), medical directors (3), the PA intake lead, requesting providers, CMH IT.

## 6. Current state
See the opportunity canvas mini-lab: AS-IS map and baseline (11.0 min touch time; expedited decision median 38 h).

## 7. Future state
See the pilot plan mini-lab: TO-BE map (ClaimPilot lane; coordinators verify flagged fields; clinicians decide).

## 8. Functional requirements
| ID | Requirement | Priority | Source |
|---|---|---|---|
| FR-01 | The system shall pick up every request in the PA mailbox within 2 minutes of arrival, 24 hours a day. | Must | Taylor Brooks email |
| FR-02 | The system shall extract the PA fields from the request form, service codes and clinical notes with confidence and page. | Must | Taylor Brooks email |
| FR-03 | The system shall check eligibility, the PA-required list for the member's plan and the provider's gold-card status from data. | Must | TK (PA-required list, gold card) |
| FR-04 | The system shall send the standard request for information to the provider within 5 minutes when a mandatory document or field is missing. | Must | Opportunity O3 |
| FR-05 | The system shall show coordinators only requests with flagged fields or failed checks. | Must | Taylor Brooks email |
| FR-06 | The system shall create the case in the CoreClaims UM module and queue it for a clinical reviewer. | Must | Current process |
| FR-07 | The system shall give reviewers a summary of diagnosis, requested service and clinical findings with page references, and shall never show a recommended decision. | Must | Dr. Morgan Hayes note |
| FR-08 | The system shall show the elapsed time since receipt for every open request and alert the intake lead at 18 hours for expedited requests. | Must | CMH 24-hour target; CMS-0057-F |
| FR-09 | The system shall let the intake lead switch PriorAuth back to manual handling with one setting. | Must | Rollback |

## 9. Data requirements
| ID | Requirement | Priority | Source |
|---|---|---|---|
| DR-01 | The system shall capture member_id, patient_name, date_of_birth, requesting_npi, service_codes (CPT/HCPCS), diagnosis_codes (ICD-10-CM), urgency, planned_date and ordering_clinician as critical fields. | Must | PA request form |
| DR-02 | The system shall store amounts as decimal USD and dates and times as ISO 8601 with the time zone. | Must | ClaimPilot standard |
| DR-03 | The system shall keep all data and processing in US regions covered by a signed BAA. | Must | CMH HIPAA policy (sample) |

## 10. Integration requirements
| ID | Requirement | Priority | Source |
|---|---|---|---|
| IR-01 | The system shall read and send PA mailbox email through Microsoft Graph with a permission limited to that mailbox. | Must | ClaimPilot pattern |
| IR-02 | The system shall read eligibility, the PA-required list and the gold-card table from PolicyAdmin. | Must | A-01 |
| IR-03 | The system shall create UM cases through the CoreClaims UM SOAP service with the ClaimPilot id as external reference. | Must | D-01 |

## 11. Non-functional requirements
ClaimPilot NFRs apply, with availability 99.5% around the clock (night on-call for expedited requests) and extraction p95
at most 60 s per request.

## 12. Acceptance criteria
| ID | Covers | Given | When | Then |
|---|---|---|---|---|
| AC-01 | FR-01 | a PA request arrives at 02:10 | 2 minutes pass | a request exists with all attachments |
| AC-02 | FR-02 | a request from the UAT set | extraction finishes | every critical field has a value or null, a confidence and a page |
| AC-03 | FR-03 | a request for a service that is not on the PA-required list of the member's plan | checks run | the request is flagged "PA not required" for the coordinator with the list version |
| AC-04 | FR-04 | a request without clinical notes | it is processed | the standard request for information is sent to the provider within 5 minutes |
| AC-05 | FR-05 | 10 requests, 6 with no flags | the coordinator opens the queue | only the 4 flagged requests are listed |
| AC-06 | FR-06 | a request with no flags | processing finishes | a UM case exists in CoreClaims in the reviewer queue |
| AC-07 | FR-07 | a nurse opens a request | the summary is shown | it lists diagnosis, service and findings with page numbers and no recommendation |
| AC-08 | FR-08 | an expedited request open for 18 hours | the clock reaches 18 hours | the intake lead gets an alert |
| AC-09 | FR-09 | the switch is set to manual | a request arrives | it goes to the manual queue and nothing is created automatically |

## 13. Assumptions, constraints and dependencies
A-01 PA list data, A-02 SOAP pattern, D-01 WSDL, D-02 reviewer time (RAID log of the pilot plan mini-lab).

## 14. Risks
R-01 handwritten clinical notes, R-02 reviewers bypass the summary, R-03 wrong PA-list rule.

## 15. Glossary
PA: prior authorization. Gold card: a provider exempt from PA for listed services. UM: utilization management.
Expedited: a request where the standard timeframe could seriously jeopardize the member's life, health or function.

## 16. Sign-off
| Name | Role | Decision | Date |
|---|---|---|---|
| Taylor Brooks (sample) | Prior Authorization Intake Lead | Approved | 2027-05-03 |
| Dr. Morgan Hayes (sample) | Medical Director, Utilization Management | Approved | 2027-05-03 |
