# ClaimPilot: High-Level Design (HLD)

| | |
|---|---|
| Client | Cascade Mutual Health (sample) ("CMH") |
| Document | HLD v1.0, Dec 17, 2026 |
| Authors | Paddy (Lead FDE, PaddyMaddy), reviewed by Riley Bennett (sample), Enterprise Architect |
| Status | Approved with conditions at the GenAI architecture review of Dec 18, 2026 (see `docs/adr/` and the review record) |

## 1. Purpose and scope
ClaimPilot reads reimbursement claim documents, extracts the 38 intake fields, checks them against policy and business
rules, registers clean claims in CoreClaims and sends only doubtful claims to an intake reviewer.
In scope: email and mailroom-scan channels, intake up to "registered in CoreClaims", the review workbench, operations
dashboard. Out of scope: claims adjudication and settlement (unchanged), the claimant portal (phase 2), policy-plan document
Q&A for claims examiners (phase 2, AI-05 / DA-04 are shown dotted).

## 2. Business context
| Measure | Baseline (Dec 2026) | Target (pilot exit) |
|---|---|---|
| Intake effort per claim | 14.0 min | 4.0 min |
| Claims with a critical keying error | 6.5% | at most 1.5% |
| Straight-through intake | 0% | 60% |
| Intake turnaround p90 | 5.0 business days | at most 1 business day |

## 3. Functional requirements (summary; full list in the BRD)
| ID | Requirement |
|---|---|
| FR-01 | Ingest claim emails and mailroom scans with all attachments; one claim per email thread |
| FR-02 | Classify each document (claim form, itemized bill, discharge summary, pharmacy bill, lab report, medical records, assignment of benefits form) |
| FR-03 | Extract the 38 intake fields with a confidence score and the page each value came from |
| FR-04 | Check completeness of mandatory documents and send a deficiency email from an approved template |
| FR-05 | Validate coverage, member, duplicates and amount thresholds against PolicyAdmin and business rules |
| FR-06 | Register validated claims in CoreClaims and store the CoreClaims claim number |
| FR-07 | Send low-confidence or rule-failing claims to the review workbench, with the document page beside each field |
| FR-08 | Record every value, change, decision and model version in an audit trail |
| FR-09 | Show volumes, straight-through rate, queue ages and errors on an operations dashboard |
| FR-10 | Raise a ServiceNow incident when an integration fails beyond its retry budget |

## 4. Non-functional requirements
Every NFR has a number and a way to verify it. "Fast", "secure" or "scalable" without a number is not an NFR.

| ID | Category | Requirement | Target | Verified by |
|---|---|---|---|---|
| NFR-01 | Availability | Intake service available in business hours (Mon-Fri 07:00-19:00 MT) | 99.5% per month | Azure Monitor availability test, monthly SLO report |
| NFR-02 | Latency | Mail received to "registered" or "in review queue" | p95 at most 120 s | OpenTelemetry trace duration, dashboard panel |
| NFR-03 | Latency | Review workbench page load | p95 at most 2 s | Browser timing in Application Insights |
| NFR-04 | Throughput | Sustained claims processed at month-end peak (3x the daily average) | 400 claims per hour for 4 hours | Load test with 1,600 sample claims before go-live |
| NFR-05 | Accuracy | Critical-field accuracy after review | at least 98% | Weekly QA sample of 200 claims |
| NFR-06 | Accuracy | Model-only critical-field accuracy on straight-through claims (confidence at least 0.90) | at least 97% | Eval harness on the 500-claim golden set, every release |
| NFR-07 | Data location (HIPAA) | Claim documents (PHI), extracted data and model processing stay in US regions, under business associate agreements (BAAs) | 100% of claim data | Architecture review, cloud region policy, signed BAA (ADR-0002) |
| NFR-08 | Security | Reviewer sign-in with Entra ID SSO and MFA; role-based access | 100% of users; 0 shared accounts | Entra ID sign-in logs, quarterly access review |
| NFR-09 | Privacy | No personal data in application logs or telemetry | 0 findings | Log scanning rule in CI and a monthly sample review |
| NFR-10 | Auditability | Every field value traceable to document, page, model, prompt version and reviewer | 100% of registered claims | Audit query test in UAT |
| NFR-11 | Recoverability | Recovery point and recovery time objectives | RPO 15 min, RTO 4 h | Restore drill before go-live |
| NFR-12 | Cost | Model and OCR run cost per claim | at most $0.05 | Monthly cost report from LLM telemetry and the cloud bill |
| NFR-13 | Maintainability | Prompt or model change released only after the eval gate passes | 100% of releases | CI pipeline gate (AI-04) |

## 5. Architecture overview
Layers: channels, experience, application and orchestration, AI, data, and CMH systems; security and observability run
across all of them. Processing is asynchronous: a queue sits between ingestion and extraction (ADR-0003). The LLM only
extracts; decisions use deterministic rules (ADR-0005). Three deployables, one code base (ADR-0004).

```mermaid
flowchart LR
  subgraph Channels
    CH01["CH-01 Claims mailbox (M365)"]
    CH02["CH-02 Mailroom scan upload"]
    CH03["CH-03 Claimant portal (phase 2)"]
  end
  subgraph Experience
    UX01["UX-01 Review workbench"]
    UX02["UX-02 Operations dashboard"]
  end
  subgraph Application
    AP01["AP-01 Mail and upload ingestor"]
    AP02[["AP-02 Intake queue (Service Bus)"]]
    AP03["AP-03 Claims API"]
    AP04["AP-04 Rules and validation service"]
    AP05["AP-05 Integration adapters"]
  end
  subgraph AI
    AI01["AI-01 OCR service"]
    AI02["AI-02 Extraction service (LLM)"]
    AI03["AI-03 Prompt and model registry"]
    AI04["AI-04 Eval harness"]
    AI05["AI-05 Policy Q&A (RAG, phase 2)"]
  end
  subgraph Data
    DA01[("DA-01 Document store")]
    DA02[("DA-02 Operational DB")]
    DA03[("DA-03 Audit log")]
    DA04[("DA-04 Plan document index (phase 2)")]
  end
  subgraph CMH["CMH systems"]
    EX01["EX-01 PolicyAdmin"]
    EX02["EX-02 CoreClaims"]
    EX03["EX-03 ServiceNow"]
    EX04["EX-04 Microsoft Entra ID"]
  end
  CH01 -->|Graph API| AP01
  CH02 --> AP01
  CH03 -.-> AP03
  AP01 -->|PDFs| DA01
  AP01 -->|POST /claims| AP03
  AP03 -->|claim.received| AP02
  AP02 --> AI01
  AI01 -->|page text| AI02
  AI02 -->|fields + confidence| AP04
  AI03 -.->|prompt + model version| AI02
  AI04 -.->|release gate| AI02
  AP04 -->|lookups, register| AP05
  AP05 -->|REST| EX01
  AP05 -->|SOAP| EX02
  AP05 -->|incident| EX03
  AP03 --> DA02
  AP03 --> DA03
  UX01 -->|REST, OIDC| AP03
  UX02 --> AP03
  EX04 -.->|tokens| AP03
  AI05 -.-> DA04
```

## 6. Components
| ID | Component | Layer | Responsibility | Technology (decision) |
|---|---|---|---|---|
| CH-01 | Claims mailbox (M365) | Channels | Receives claim emails | Exchange Online shared mailbox `claims@cascade-mutual.example.com` |
| CH-02 | Mailroom scan upload | Channels | Mailroom staff upload scanned PDFs | Existing mailroom scanner flow, drops into an upload folder |
| CH-03 | Claimant portal (phase 2) | Channels | Claimants upload documents directly | Out of scope for the pilot |
| UX-01 | Review workbench | Experience | Shows doubtful fields beside the document page; approve, correct, query, reject | Web app served by AP-03, Entra ID sign-in |
| UX-02 | Operations dashboard | Experience | Volumes, straight-through rate, queue age, errors | Azure Monitor workbook on OB-02 data |
| AP-01 | Mail and upload ingestor | Application | Pulls new mail and uploads, stores PDFs, calls POST /claims with an idempotency key | Python worker, Microsoft Graph (mailbox-scoped permission) |
| AP-02 | Intake queue (Service Bus) | Application | Decouples ingestion from extraction; retries; dead-letter queue | Azure Service Bus queue, East US (ADR-0003) |
| AP-03 | Claims API | Application | The contract for claims, review tasks and registration (LLD, OpenAPI) | Python FastAPI, behind CMH's application gateway |
| AP-04 | Rules and validation service | Application | Completeness, policy, duplicate and amount rules; routing | Python rules engine, rules in versioned YAML (ADR-0005) |
| AP-05 | Integration adapters | Application | PolicyAdmin REST, CoreClaims SOAP, ServiceNow Table API; retries and circuit breaker | Python, httpx and zeep |
| AI-01 | OCR service | AI | Turns scanned pages into text with layout | Self-hosted OCR container in CMH's subscription (no data leaves the region) |
| AI-02 | Extraction service (LLM) | AI | Fields as structured JSON with confidence and source page; escalation on low confidence | claude-haiku-5-5, escalation claude-sonnet-5-5; hosting per ADR-0002 |
| AI-03 | Prompt and model registry | AI | Versioned prompts, schemas and model ids; every output records them | Git repository + release tags |
| AI-04 | Eval harness | AI | Golden-set evals on every prompt or model change; nightly drift run | Python, runs in CI |
| AI-05 | Policy Q&A (RAG, phase 2) | AI | Answers claims examiners' policy questions with clause citations | Phase 2 (mini-lab design) |
| DA-01 | Document store | Data | Original PDFs, immutable, 90-day retention in ClaimPilot (CoreClaims keeps the record) | Azure Blob Storage, East US, private endpoint |
| DA-02 | Operational DB | Data | Claims, documents, fields, validations, review tasks | Azure Database for PostgreSQL flexible server |
| DA-03 | Audit log | Data | Append-only record of every value, change and decision | Append-only table + daily export to immutable storage |
| DA-04 | Plan document index (phase 2) | Data | Chunks and embeddings of plan documents | Phase 2 |
| EX-01 | PolicyAdmin | CMH systems | Enrollment and eligibility: policy, member, coverage dates | REST, read-only |
| EX-02 | CoreClaims | CMH systems | System of record for claims | `ClaimRegistration` SOAP service via the integration layer |
| EX-03 | ServiceNow | CMH systems | IT incidents | Table API |
| EX-04 | Microsoft Entra ID | CMH systems | Identity provider | OIDC (users), OAuth 2.0 client credentials and managed identities (services) |
| SE-01 | SSO, MFA and RBAC | Security | Roles: reviewer, team lead, ops viewer, admin | Entra ID app roles, conditional access |
| SE-02 | Key Vault and managed identities | Security | No secrets in code or config files | Azure Key Vault, managed identities |
| SE-03 | Private endpoints and WAF | Security | No public endpoints for data services; one ingress | Private endpoints, CMH application gateway with WAF |
| SE-04 | PII redaction and prompt-injection guard | Security | Logs without personal data; document text treated as data, never as instructions | Redaction filter in logging, strict output schema, no tools for the extraction model |
| OB-01 | OpenTelemetry instrumentation | Observability | Traces, metrics and logs with a claim correlation id | OpenTelemetry SDK for Python |
| OB-02 | Azure Monitor / Application Insights | Observability | Storage, dashboards, availability tests | Azure Monitor |
| OB-03 | LLM telemetry | Observability | Tokens, latency, model and prompt version, confidence, escalation rate per call | Custom metrics on OB-01 |
| OB-04 | Alerts to on-call and ServiceNow | Observability | Alert rules route to on-call; integration failures open incidents | Azure Monitor alerts, action group |

## 7. AI layer
1. **Pipeline per claim:** OCR (AI-01) -> page text -> extraction prompt `extract_claim` (AI-03 version) -> JSON that must
   match the `claim_extraction` schema -> per-field confidence. A critical field below 0.90 triggers one escalation call to
   the stronger model; still below 0.90 sends the claim to review. Schema failures retry once, then go to review.
2. **Critical fields** (12 of 38): policy number, member id, patient name, admission date, discharge date, hospital name,
   billing provider NPI, itemized bill number, itemized bill amount, claimed amount, billing provider tax ID, Type of bill.
3. **Guardrails:** the model gets no tools and no write access; document text is wrapped and labeled as data; output is
   validated against the schema; amounts are cross-checked (claimed amount at most the sum of bills); dates are checked for
   order. A value the model "found" that is not on the cited page is flagged by a string-match check.
4. **Human in the loop:** reviewers see only doubtful fields, each beside its page. Their corrections become eval cases.
5. **Versioning:** every extracted value stores `model_id` and `prompt_version`; a change of either is a release that
   must pass the eval gate (NFR-13).

## 8. Data layer
| Data | Classification (CMH policy, sample) | Where | Retention in ClaimPilot |
|---|---|---|---|
| Claim PDFs | PHI: restricted | DA-01 | 90 days after registration, then purged (CoreClaims is the record) |
| Extracted fields, validations, review tasks | Restricted | DA-02 | 90 days after registration |
| Audit events | Restricted | DA-03 + immutable export | 8 years |
| Telemetry | Internal, no personal data (NFR-09) | OB-02 | 90 days |

The HIPAA Privacy and Security Rules apply: CMH is the covered entity; PaddyMaddy and the model provider are business
associates under signed BAAs. Use and disclosure follow the minimum necessary standard; access to PHI is logged (DA-03).

## 9. Security
- Identity: users sign in with Entra ID (OIDC, MFA by conditional access); services use managed identities or client
  credentials; app roles drive authorization in AP-03.
- Network: data services only through private endpoints; the only ingress is CMH's application gateway with WAF.
- Data: encryption at rest (platform-managed keys, customer-managed keys for DA-01) and TLS 1.2 or later in transit.
- AI-specific: prompt injection through document text (SE-04), no personal data in prompts beyond what extraction needs,
  provider contract with no training on CMH data and in-region processing (ADR-0002).
- Vendor and access: PaddyMaddy engineers use named CMH accounts with just-in-time access; no data on laptops.

## 10. Observability
| Signal | Source | SLO / threshold | Alert | Owner |
|---|---|---|---|---|
| End-to-end intake duration | OB-01 trace per claim | p95 at most 120 s (NFR-02) | p95 above 180 s for 15 min | ClaimPilot on-call |
| Queue age | AP-02 metrics | oldest message under 10 min | over 20 min | ClaimPilot on-call |
| Dead-letter messages | AP-02 | 0 | any message | ClaimPilot on-call |
| Escalation rate | OB-03 | 10-20% | above 30% for 1 hour (possible drift) | Lead FDE |
| Review rate | AP-04 | at most 40% | above 50% for a day | Process owner |
| Schema failures | OB-03 | under 0.5% | above 2% for 30 min | Lead FDE |
| Integration errors | AP-05 | under 1% | retry budget spent: ServiceNow incident | CMH IT Applications |
| Cost per claim | OB-03 + billing | at most $0.05 (NFR-12) | above $0.04 weekly average | Engagement lead |

## 11. Deployment
Three environments (dev, test, prod) in CMH's Azure tenant, region East US; dev uses synthetic documents only.
Deployables: `api` (AP-03 + UX-01), `worker` (AP-01, AI-01 calls, AI-02, AP-04), `adapters` (AP-05). Infrastructure as code.

## 12. Risks and open decisions
| Item | Handling |
|---|---|
| Is a BAA with US-only processing available for the chosen model? | ADR-0002: signed by Jan 15, 2027, else self-host for extraction |
| CoreClaims SOAP service capacity at month-end | Load test with CMH IT (NFR-04); adapter rate limit 10 calls per second |
| Reviewer trust in AI-filled fields | Show the page beside each field; measure override rate |

## 13. Traceability: NFR to components
| NFR | Components |
|---|---|
| NFR-01 | AP-03, AP-02, OB-02 |
| NFR-02 | AP-01, AP-02, AI-01, AI-02, AP-04, OB-01 |
| NFR-03 | UX-01, AP-03 |
| NFR-04 | AP-02, AI-02, AP-05 |
| NFR-05 | AI-02, AI-04 |
| NFR-06 | AI-02, AI-04 |
| NFR-07 | DA-01, DA-02, AI-01, AI-02 |
| NFR-08 | SE-01, EX-04 |
| NFR-09 | SE-04, OB-01 |
| NFR-10 | DA-03, AI-03 |
| NFR-11 | DA-01, DA-02, DA-03 |
| NFR-12 | OB-03 |
| NFR-13 | AI-03, AI-04 |
