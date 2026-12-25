# Business Requirements Document: ClaimPilot (AI-assisted claim intake)

## 0. Document control
| Version | Date | Status | Author | Approvers |
|---|---|---|---|---|
| 0.9 | 2027-01-04 | Review | Maddy (PaddyMaddy) | |
| 1.0 | 2027-01-08 | Approved | Maddy (PaddyMaddy) | Alex Rivera (sample), Jordan Lee (sample), Casey Nguyen (sample) |

Client: Cascade Mutual Health (sample). Related: HLD v1.0, scope statement v1.0, business case v1.0, RAID log.

## 1. Executive summary
Cascade Mutual Health (sample) registers 18,000 paper and PDF claims a month by hand: each claim takes 14.0 minutes of
intake work, a median of 2.6 business days to reach CoreClaims, and 6.5% are keyed with a critical error. ClaimPilot
will read the claim documents, fill the intake fields, apply CMH's rules, register clean claims and route doubtful ones
to reviewers. Targets for the pilot: intake effort at most 5.0 minutes per claim, critical keying errors at most 1.5%,
intake turnaround p90 at most 1 business day. The pilot covers the Denver and Austin intake teams (40% of volume).

## 2. Business problem
Claims are opened, checked and retyped from PDFs into the CoreClaims green screen; rules for odd documents exist only in
people's heads (estimate statements, employer riders, net amounts); missing documents are found on day 2-3. The result
is a 1,200-3,500 claim backlog, about 1,100 status calls a week and $168,750 a month of intake and rework effort.

## 3. Objectives and success metrics
| Objective | Metric (see success metrics v1.0) | Baseline | Pilot target |
|---|---|---|---|
| Less manual work | M1 intake effort per claim | 14.0 min | at most 5.0 min |
| Fewer errors | M3 critical keying error rate | 6.5% | at most 1.5% |
| Faster registration | M4 intake turnaround p90 | 5.0 business days | at most 1.0 |
| Earlier deficiency requests | M5 deficiency email on day 0 | about 10% | at least 95% |

## 4. Scope
### In scope
Reimbursement claims from the claims mailbox and mailroom scans; extraction of 38 intake fields; business rules;
registration in CoreClaims; deficiency and claim-number emails; review workbench; operations dashboard; audit trail.
### Out of scope
Claims adjudication, settlement, ICD-10 coding, fraud scoring, automatic settlement, provider portal, prior authorization
prior authorization, changes inside CoreClaims.

## 5. Stakeholders and users
| Group | Role in ClaimPilot | Count (pilot) |
|---|---|---|
| Intake reviewers (today's intake specialists) | Review doubtful claims in the workbench | 16 |
| Intake team leads | Review claims above $200,000; watch the queue | 2 |
| Claims operations management | Dashboard, KPIs | 3 |
| CMH IT Applications | Run and support integrations | 4 |
| Hospitals and billing services | Receive deficiency and claim-number emails | about 7,200 a month |

## 6. Current state
See the AS-IS map and baseline report. Key facts: 14.0 minutes of touch time per claim, 22% incomplete at
first submission, 6.5% critical errors (claimed amount most often wrong), turnaround median 2.6 / p90 5.0 business days.

## 7. Future state
See the TO-BE map: ClaimPilot ingests, extracts, checks and registers; reviewers see only doubtful fields beside the
document page; deficiency emails go out on day 0; submitters get the claim number by email at registration.

## 8. Functional requirements
| ID | Requirement | Priority | Source |
|---|---|---|---|
| FR-01 | The system shall ingest every new email in the claims mailbox and every mailroom upload, with all attachments, within 5 minutes of arrival. | Must | Discovery, scoping D2 |
| FR-02 | The system shall treat one email thread or one mailroom upload as one claim and keep all its documents together. | Must | Shadowing 2026-12-08 |
| FR-03 | The system shall classify each document as claim form, itemized bill, estimate statement, discharge summary, pharmacy bill, lab report, medical records, assignment of benefits form or other. | Must | Nouns (discovery) |
| FR-04 | The system shall extract the 38 intake fields of section 9 with a confidence between 0 and 1 and the document page of each value. | Must | Scoping D1 |
| FR-05 | The system shall apply the business rules BR-01 to BR-14 (TDD) to every claim and record each result with the rule id and rules version. | Must | Tacit rules TK-1..TK-6 |
| FR-06 | The system shall send a deficiency email from an approved template on the day a mandatory document is found missing. | Must | Problem analysis |
| FR-07 | The system shall register claims that pass all rules with every critical field at confidence 0.90 or more in CoreClaims without human touch. | Must | TO-BE |
| FR-08 | The system shall send every other claim to the review workbench with the reason and the doubtful fields highlighted beside their source page. | Must | TO-BE |
| FR-09 | The system shall let a reviewer approve, correct, query or reject a claim, and shall require a reason for query and reject. | Must | TO-BE |
| FR-10 | The system shall route claims with a claimed amount above $200,000 to a team lead for review before registration. | Must | TK-3, scoping D6 |
| FR-11 | The system shall email the submitter the CoreClaims claim number within 15 minutes of registration. | Should | Original request (status) |
| FR-12 | The system shall record every value, change, decision and the model and prompt versions used in an audit trail. | Must | NFR-10 |
| FR-13 | The system shall show volumes, straight-through rate, review queue by age and integration errors on a dashboard. | Should | Chris Walker (sample) |
| FR-14 | The system shall raise one ServiceNow incident when an integration fails beyond its retry budget, and update it on recovery. | Must | LLD F6 |
| FR-15 | The system shall let a team lead reassign review tasks between reviewers. | Could | Shadowing |
| FR-16 | The system shall let an authorized user switch all intake back to manual handling with one setting (kill switch). | Must | Rollback plan |

## 9. Data requirements
| ID | Requirement | Priority | Source |
|---|---|---|---|
| DR-01 | The system shall capture these 12 critical fields: policy_no, member_id, patient_name, admission_date, discharge_date, hospital_name, billing_npi, patient_control_no, total_charges, claimed_amount, tax_id, type_of_bill. | Must | QA error fields |
| DR-02 | The system shall capture these 26 further fields: subscriber_name, patient_relationship, patient_address, patient_zip, patient_dob, patient_sex, policy_type, employer_name, provider_city, provider_state, provider_zip, attending_npi, principal_diagnosis_code, other_diagnosis_codes, principal_procedure_code, revenue_codes, admission_type, admission_source, discharge_status, prior_auth_number, pharmacy_bill_total, lab_total, non_covered_charges, other_payer_name, other_payer_paid, documents_received. | Must | CoreClaims intake screens |
| DR-03 | The system shall store amounts as decimal USD with two places and dates as ISO 8601 (YYYY-MM-DD). | Must | LLD |
| DR-04 | The system shall define claimed_amount as the itemized bill total minus non-covered charges, plus pharmacy and investigation bills. | Must | TK-5 |
| DR-05 | The system shall keep claim documents and extracted data for 90 days after registration and audit events for 8 years. | Must | CMH retention policy (sample) |
| DR-06 | The system shall store and process all claim data (PHI) only in US regions under signed BAAs. | Must | HIPAA, CMH policy (sample), ADR-0002 |
| DR-07 | The system shall not write personal data into logs or telemetry. | Must | NFR-09 |
| DR-08 | The system shall mask member IDs to the last 4 characters on every screen except the review of that field. | Should | CISO |

## 10. Integration requirements
| ID | Requirement | Priority | Source |
|---|---|---|---|
| IR-01 | The system shall read the claims mailbox through Microsoft Graph with an application permission limited to that mailbox. | Must | IT session |
| IR-02 | The system shall read coverage, member and rider data from PolicyAdmin `GET /policies/{policyNo}` using OAuth 2.0 client credentials. | Must | IT session |
| IR-03 | The system shall register claims through the CoreClaims `ClaimRegistration` SOAP service, sending the ClaimPilot claim id as external reference. | Must | IT session, F-04 |
| IR-04 | The system shall create and update incidents through the ServiceNow Table API in the "Claims Applications" group. | Must | IT session |
| IR-05 | The system shall sign users in with Microsoft Entra ID and authorize them by app role (reviewer, team lead, ops viewer, admin). | Must | CISO |

## 11. Non-functional requirements
The HLD v1.0 NFR-01..NFR-13 apply. The ones users notice: workbench page load p95 at most 2 s (NFR-03); mail to
registered or in review p95 at most 120 s (NFR-02); availability 99.5% in business hours (NFR-01).

## 12. Acceptance criteria
| ID | Covers | Given | When | Then |
|---|---|---|---|---|
| AC-01 | FR-01, FR-02 | an email with 6 PDF attachments arrives in the claims mailbox | 5 minutes pass | one claim exists with 6 documents and status received or later |
| AC-02 | FR-03 | a claim with an estimate statement and no itemized bill | the claim is processed | the estimate statement is classified as estimate statement and BR-02 fails |
| AC-03 | FR-04 | a claim from the UAT set with known values | extraction finishes | all 38 fields have a value or null, a confidence and a page |
| AC-04 | FR-05 | any processed claim | a reviewer opens it | each rule result shows rule id, result and rules version |
| AC-05 | FR-06 | a claim without an assignment of benefits form arrives at 11:00 | the claim is processed | a deficiency email from template DEF-02 is sent the same day |
| AC-06 | FR-07 | a complete claim that passes all rules with all critical confidences at least 0.90 | processing finishes | the claim is registered in CoreClaims and no review task exists |
| AC-07 | FR-08 | a claim whose total_charges has confidence 0.62 | processing finishes | a review task with reason low_confidence exists and total_charges is highlighted beside its page |
| AC-08 | FR-09 | a reviewer chooses reject without a reason | they submit | the decision is refused with a message asking for a reason |
| AC-09 | FR-10 | a claim with claimed amount $310,000 that passes all other rules | processing finishes | a review task with reason amount_threshold is assigned to the team lead queue |
| AC-10 | FR-11 | a claim is registered | 15 minutes pass | the submitter has an email with the claim number |
| AC-11 | FR-12 | a reviewer corrects a field | an auditor queries the claim | the original value, new value, reviewer, time, model id and prompt version all appear |
| AC-12 | FR-13 | 10 claims in review, the oldest 3 hours old | the team lead opens the dashboard | the queue shows 10 claims and the oldest age as 3 h |
| AC-13 | FR-14 | CoreClaims is unavailable for 10 minutes | 20 claims are ready to register | exactly one ServiceNow incident is open and all 20 claims register after recovery with no duplicates |
| AC-14 | FR-15 | a team lead and two reviewers | the lead reassigns a task | the task appears in the new reviewer's queue and the audit trail shows the change |
| AC-15 | FR-16 | the kill switch is set to manual | a new claim arrives | the claim is stored and placed in the manual queue; nothing is registered automatically |

## 13. Assumptions, constraints and dependencies
Assumptions A-01..A-05, dependencies D-01..D-04 (RAID log). Constraints: PHI only in US regions under BAAs (HIPAA); no CoreClaims changes before
Mar 15, 2027; no go-live in the last five working days of a month.

## 14. Risks
Top risks R-01 (residency confirmation), R-03 (amount misreads), R-02 (golden set too clean), R-07 (change resistance); see RAID log.

## 15. Glossary
See `glossary.md` from discovery. Straight-through: registered with no human touch at intake. Critical field: one of the 12 in DR-01.

## 16. Sign-off
| Name | Role | Decision | Date |
|---|---|---|---|
| Alex Rivera (sample) | Head of Claims Operations | Approved | 2027-01-08 |
| Jordan Lee (sample) | COO, sponsor | Approved | 2027-01-08 |
| Casey Nguyen (sample) | Head of IT Applications | Approved (IR-03 subject to D-03) | 2027-01-08 |
