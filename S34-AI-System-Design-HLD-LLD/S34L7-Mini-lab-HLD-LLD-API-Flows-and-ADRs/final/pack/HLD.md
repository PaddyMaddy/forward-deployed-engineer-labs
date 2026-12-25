# Policy Q&A assistant: High-Level Design (HLD)

| | |
|---|---|
| Client | Cascade Mutual Health (sample) |
| Document | HLD v1.0 (mini-lab reference answer) |
| Status | Draft for architecture review |

## 1. Purpose and scope
Claims examiners ask questions about a specific policy ("Is cataract surgery covered for this member, and at what level?") and
get a short answer with the clauses it rests on, including group riders. In scope: questions about one policy at
a time, clause retrieval, answers with citations, feedback. Out of scope: deciding a claim, questions across policies.

## 2. Business context
| Measure | Baseline | Target |
|---|---|---|
| Time searching plan documents per complex claim | 6-8 min | at most 2 min |
| Questions answered with the correct clause | not measured | at least 90% |

## 3. Functional requirements (summary)
| ID | Requirement |
|---|---|
| FR-01 | Ask a question about one policy number and get an answer with clause citations |
| FR-02 | Apply group riders on top of the plan document |
| FR-03 | Answer "not found" when no clause supports an answer |
| FR-04 | Open the cited clause text and page |
| FR-05 | Give thumbs up / down feedback with a comment |
| FR-06 | Re-index a plan document or rider when it changes |

## 4. Non-functional requirements
| ID | Category | Requirement | Target | Verified by |
|---|---|---|---|---|
| NFR-01 | Latency | Answer time | p95 at most 8 s | Trace duration on the dashboard |
| NFR-02 | Accuracy | Answers citing the correct clause | at least 90% on a 150-question set | Eval harness every release |
| NFR-03 | Safety | Out-of-policy questions answered "not found" | 100% of 30 test questions | Eval harness every release |
| NFR-04 | Availability | Business hours availability | 99.5% per month | Availability test |
| NFR-05 | Data location | Plan documents, index and processing in US regions under BAAs | 100% | Region policy, signed BAA |
| NFR-06 | Cost | Model and search cost per question | at most $0.03 | Monthly cost report |
| NFR-07 | Freshness | A changed plan document or rider is searchable | within 24 h | Index job report |
| NFR-08 | Security | Only claims examiners and admins can ask | 100% role-checked requests | Access test in UAT |

## 5. Architecture overview
```mermaid
flowchart LR
  UX01["UX-01 Q&A panel in the review workbench"] --> AP01["AP-01 Policy Q&A API"]
  AP01 --> EX01["EX-01 PolicyAdmin"]
  AP01 --> DA02[("DA-02 Clause index (pgvector)")]
  AP01 --> AI01["AI-01 Answer model"]
  AP01 --> DA03[("DA-03 Q&A audit log")]
  AP02["AP-02 Indexing job"] --> EX02["EX-02 Product library"]
  AP02 --> DA01[("DA-01 Plan document store")]
  AP02 --> AI02["AI-02 Embedding model (self-hosted)"]
  AP02 --> DA02
  AI03["AI-03 Eval harness"] -.-> AI01
  EX03["EX-03 Microsoft Entra ID"] -.-> AP01
```

## 6. Components
| ID | Component | Layer | Responsibility | Technology (decision) |
|---|---|---|---|---|
| UX-01 | Q&A panel in the review workbench | Experience | Ask, read answer, open clause, give feedback | Existing workbench (UX-01 of ClaimPilot) |
| AP-01 | Policy Q&A API | Application | Retrieval, prompt, citation check, audit | FastAPI module in the `api` deployable |
| AP-02 | Indexing job | Application | Split plan documents into clauses, embed, upsert | Scheduled job in the `worker` deployable |
| AI-01 | Answer model | AI | Answer from the retrieved clauses only, as JSON with citations | claude-sonnet-5-5 (hosting as ClaimPilot ADR-0002) |
| AI-02 | Embedding model (self-hosted) | AI | Clause and question embeddings | Open-weights multilingual embedding model on CPU in CMH's tenant |
| AI-03 | Eval harness | AI | 150 answerable + 30 out-of-policy questions | Same harness as ClaimPilot |
| DA-01 | Plan document store | Data | PDFs of plan documents and riders | Blob storage, East US |
| DA-02 | Clause index (pgvector) | Data | One row per clause: text, ids, embedding | PostgreSQL + pgvector (ADR-0001) |
| DA-03 | Q&A audit log | Data | Question, answer, citations, model, user | Append-only table |
| EX-01 | PolicyAdmin | CMH systems | Product, plan and riders of a policy | REST, read-only |
| EX-02 | Product library | CMH systems | Source plan documents | SharePoint, read-only |
| EX-03 | Microsoft Entra ID | CMH systems | Sign-in and app roles | OIDC |
| SE-01 | Role check and data scope | Security | Claims examiner role; retrieval limited to one policy's documents | App roles, query filter |
| OB-01 | Telemetry | Observability | Latency, not-found rate, feedback, cost | OpenTelemetry |

## 7. AI layer
Retrieve the top 8 clauses for the policy's product plus its riders (hybrid: keyword + vector), answer only from
them, return JSON with citations; the API checks every cited clause id was retrieved and every quote is in the clause
text, else returns "not found" (ADR-0002). Riders outrank plan clauses on the same topic.

## 8. Data layer
Clause rows: product code, clause id, heading, text, page, version, valid from; rider rows add policy or group id.
Old versions are kept for questions about claims under older plan documents.

## 9. Security
Claims examiner role only; retrieval filtered to one policy; no claimant personal data in prompts (question + clauses only);
audit log of every question.

## 10. Observability
Latency p95, not-found rate (alert if above 25% for a day: index may be stale), thumbs-down rate, cost per question.

## 11. Deployment
Inside the existing ClaimPilot deployables; no new service.

## 12. Risks and open decisions
| Item | Handling |
|---|---|
| Plan documents with tables (cost-sharing grids) split badly | Clause-level chunking with tables kept whole; eval on limit questions |
| Claims examiners over-trust answers | Always show the clause text next to the answer |

## 13. Traceability: NFR to components
| NFR | Components |
|---|---|
| NFR-01 | AP-01, AI-01, DA-02 |
| NFR-02 | AI-01, AI-03, DA-02 |
| NFR-03 | AP-01, AI-03 |
| NFR-04 | AP-01 |
| NFR-05 | DA-01, DA-02, AI-01, AI-02 |
| NFR-06 | OB-01 |
| NFR-07 | AP-02 |
| NFR-08 | SE-01, EX-03 |
