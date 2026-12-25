# Technical Design Document: ClaimPilot v1.0

| | |
|---|---|
| Version / date | 1.0, Jan 15, 2027 |
| Derived from | BRD v1.0 (Jan 8, 2027), HLD v1.0, LLD v1.0, ADR-0001..0006 |
| Authors | Paddy (Lead FDE), reviewed by Riley Bennett and Casey Nguyen (sample) |

## 1. Architecture
Three deployables from one code base (ADR-0004): `api` (Claims API + review workbench), `worker` (ingest, OCR,
extraction, rules), `adapters` (PolicyAdmin, CoreClaims, ServiceNow). Asynchronous processing through an Azure Service
Bus queue (ADR-0003). All resources in Azure East US behind private endpoints. Components and NFRs: HLD v1.0.

## 2. Data flows
| Step | From -> to | Data | Store |
|---|---|---|---|
| 1 Ingest | Graph (mailbox) -> worker | Email metadata, attachments | PDFs in Blob (DA-01), claim row in PostgreSQL (DA-02) |
| 2 Classify + OCR | worker -> OCR container | Page images -> page text with layout | Text in DA-02 (90 days) |
| 3 Extract | worker -> model endpoint | Page text (as data) -> 38 fields JSON with confidence and page | `extracted_fields` |
| 4 Look up | adapters -> PolicyAdmin | policy_no -> coverage dates, members, riders | Cached 10 min |
| 5 Rules | worker (rules engine) | Claim + lookups -> rule results, route | `validations` |
| 6 Route | worker | straight_through / review / deficiency | `claims.status`, `review_tasks` |
| 7 Register | adapters -> CoreClaims | 38 fields + external reference -> claim number | `claims.coreclaims_claim_no` |
| 8 Notify | worker -> Graph (send mail) | Template + claim number | Audit event |

## 3. Validation and business rules
The rules live in `rules/business_rules.yaml` (what and why, owner, version) and `rules/engine.py` (how). Each result
is stored with `rule_id` and `rules_version` (FR-05). Route precedence: **deficiency > review > straight-through**.

| Rule | Check | On failure | Route / reason | Source |
|---|---|---|---|---|
| BR-01 | Mandatory documents present: claim form, itemized bill, assignment of benefits form; medical records when claimed amount above $100,000 | fail | deficiency | Checklist (updated) |
| BR-02 | Itemized bill is not an estimate statement | fail | deficiency | TK-1 |
| BR-03 | Coverage active on the admission date | fail | review: rule_failed | PolicyAdmin |
| BR-04 | Member on the policy: member id matches and date of birth matches | fail | review: rule_failed | TK-4 |
| BR-05 | Admission date on or before discharge date | fail | review: rule_failed | Data quality |
| BR-06 | Claim received within the 90-day timely filing limit | warn | review: rule_failed | CMH provider manual (sample) |
| BR-07 | Claimed amount at most total charges minus non-covered charges plus separately billed pharmacy and lab | fail | review: rule_failed | TK-5, DR-04 |
| BR-08 | Billing provider in network (NPI on the network file) | warn | (shown to claims examiner) | Provider network file |
| BR-09 | No other claim with the same member, admission date and patient control number | fail | review: duplicate_suspected | TK-6 |
| BR-10 | Claimed amount above $200,000 goes to a team lead | fail | review: amount_threshold | TK-3, FR-10 |
| BR-11 | Group plan (policy_no starts with CMH-GRP) has its employer rider loaded | fail | review: rule_failed | TK-2 |
| BR-12 | Every critical field has confidence at least 0.90 | fail | review: low_confidence | FR-07 |
| BR-13 | Billing NPI has 10 digits and a valid Luhn check digit | warn | (shown to reviewer) | CMS NPI standard |
| BR-14 | Type of bill is 4 digits starting with 0 (UB-04 FL4) and the federal tax ID is NN-NNNNNNN | fail | review: rule_failed | UB-04 |

## 4. Exceptions
| Exception | Handling |
|---|---|
| Email with documents for two members | Split is not automatic: review task "two members" (reason rule_failed, BR-04) |
| Password-protected PDF | Stored; review task; deficiency template DEF-05 asks for an unprotected copy |
| Unreadable page (OCR confidence below 0.5 for the page) | Fields from that page get confidence 0; BR-12 routes to review |
| Non-English document | Extracted as usual; confidence usually low; review |
| Model or schema failure after retry | Status failed -> review (LLD F1, F2) |

## 5. Integrations
| Id | System | Protocol / endpoint | Auth | Timeouts / retries | Errors |
|---|---|---|---|---|---|
| IR-01 | Exchange Online (claims mailbox) | Microsoft Graph `GET /users/{mailbox}/mailFolders/inbox/messages/delta`, attachments; `POST /users/{mailbox}/sendMail` | Application permission (Mail.ReadWrite, Mail.Send) scoped to the claims mailbox with RBAC for Applications in Exchange Online (replaces the Exchange application access policy), no tenant-wide consent | 30 s; 3 retries honoring Retry-After on 429 | Poll again next cycle; alert after 3 failed cycles |
| IR-02 | PolicyAdmin | REST `GET /policies/{policyNo}` | OAuth 2.0 client credentials (Entra ID), scope `api://policyadmin/.default` | 10 s; 3 retries (2, 4, 8 s) | Hold up to 2 h, then review |
| IR-03 | CoreClaims | SOAP `ClaimRegistration` on the integration layer (WSDL v3, D-03) | Mutual TLS + WS-Security username token from Key Vault | 20 s; 3 retries (2, 8, 32 s); circuit breaker 3 failures / 60 s | Parking queue + one ServiceNow incident; replay with the same external reference |
| IR-04 | ServiceNow | Table API `POST /api/now/table/incident`, `PATCH` for updates | OAuth 2.0 client credentials | 10 s; 3 retries | Log and alert on-call |
| IR-05 | Microsoft Entra ID | OIDC authorization code + PKCE (users); client credentials / managed identity (services) | - | - | Sign-in errors shown to the user |

Field mapping to `ClaimRegistration`: one-to-one for the 38 fields (mapping table in `integration/coreclaims_mapping.csv`,
owned by Casey Nguyen, sample); amounts as decimal strings, dates as `YYYY-MM-DD`, external reference = ClaimPilot claim id.

## 6. Authentication and authorization
- Users: Entra ID sign-in (OIDC, PKCE), MFA by conditional access. The API validates the access token: issuer
  `https://login.microsoftonline.com/<tenant>/v2.0`, audience `api://claimpilot`, signature from the tenant JWKS, expiry.
- Services: managed identities for Azure resources (Blob, Service Bus, Key Vault, PostgreSQL); client credentials for
  PolicyAdmin and ServiceNow; secrets and certificates only in Key Vault.

| App role | List claims | Review decision | Reassign tasks | Kill switch | Dashboard |
|---|---|---|---|---|---|
| reviewer | yes | yes | no | no | yes |
| team_lead | yes | yes | yes | no | yes |
| ops_viewer | yes | no | no | no | yes |
| admin | yes | no | yes | yes | yes |

## 7. Audit
Every state change writes an `audit_events` row: actor, action, before / after (JSON), model id and prompt version for
extracted values, rules version for validations (FR-12, NFR-10).

## 8. Traceability
`trace_matrix.csv` maps every FR of the BRD to a TDD section and the tests that prove it; `tools/trace_check.py` fails
when an FR, a section or a test is missing.
