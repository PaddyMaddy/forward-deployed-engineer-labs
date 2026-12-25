# Technical Design Document: Claims Modernization

## 1. Architecture overview
- **Claims facade** (FastAPI): one front door for claim status. Routes each request to CLM-1998 or the new claims service by
  feature flag (strangler fig); can mirror traffic in shadow mode and compare. Implements BR-05.
- **Intake service** (FastAPI + LangGraph): reads documents, photos and voice notes, extracts the claim, checks coverage with
  policy RAG and proposes a route (fast-track, adjuster, SIU). Implements BR-01, BR-02, BR-03, BR-06.
- **Claims API + web app** (FastAPI, Next.js): adjuster work queue, overrides with reasons, approvals. Implements BR-04, BR-07.
- **Integration tools** (MCP server): legacy status, SAP payment posting, ServiceNow SIU review. Implements BR-06, BR-07.
- **Platform**: AKS in East US, Azure Database for PostgreSQL (pgvector), Key Vault, Entra ID SSO. Implements BR-08, BR-09.

## 2. Requirements traceability
| Requirement | Component | Test |
|---|---|---|
| BR-01 | intake.graph | tests/test_intake.py |
| BR-02 | intake.policy_rag | tests/test_intake.py |
| BR-03 | intake.graph (route) | tests/test_intake.py |
| BR-04 | claims_api (override) | tests/test_claims_api.py |
| BR-05 | facade | tests/test_facade.py |
| BR-06 | integrations (ServiceNow) | tests/test_claims_api.py |
| BR-07 | integrations (SAP) | tests/test_claims_api.py |
| BR-08 | claims_api.auth (RBAC, tenants) | tests/test_rbac.py |
| BR-09 | platform (region, masking) | tests/test_rbac.py |

## 3. Data
Claim (id, tenant, policy_no, loss_date, vehicle, description, estimate_usd, status, route, decisions[]), Decision (by, kind,
reason, at), Document (type, uri, extracted fields, confidence). PostgreSQL with row-level security on tenant.

## 4. Non-functional requirements
| Area | Target |
|---|---|
| Availability | 99.5% monthly for status and intake APIs |
| Latency | status p95 < 800 ms; intake decision p95 < 20 s |
| Security | Entra ID SSO, RBAC, TLS 1.2+, secrets in Key Vault, OWASP ASVS L2 |
| Privacy | data residency US (East US); PII masked in logs and traces (GLBA, NAIC Insurance Data Security Model Law as adopted by the state) |

## 5. Integration contracts
CLM-1998 status: `GET /clm/status?claim=<no>` returns fixed-width text (see legacy/). SAP: posting through the finance
payments API (simulated in this phase). ServiceNow: Table API, table `incident`, assignment group "SIU".
