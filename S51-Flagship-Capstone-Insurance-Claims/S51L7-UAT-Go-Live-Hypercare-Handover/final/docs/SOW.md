# Statement of Work: Claims Modernization, Phase 1

## Deliverables
| # | Deliverable | Acceptance |
|---|---|---|
| D1 | Design pack (BRD, TDD, AI spec, ADRs) | Sponsor sign-off |
| D2 | Claims facade with shadow mode and parity report | 99% parity over 2 weeks of shadow traffic |
| D3 | AI intake service | AI spec thresholds met on the golden set |
| D4 | Claims app and integrations (CLM-1998, SAP, ServiceNow) | UAT pass rate >= 95%, no open P1/P2 defects |
| D5 | Platform (SSO, RBAC, AKS, CI/CD, Terraform) | Security review passed |
| D6 | Go-live, 4 weeks hypercare, handover | Handover checklist signed |

## Timeline
12 weeks: discovery (2), build (7), UAT (2), go-live and hypercare start (1).

## Team and responsibilities
| Role | PaddyMaddy | Delivery team |
|---|---|---|
| Product decisions | Head of Claims | - |
| Claims process expertise | Maddy | - |
| Architecture and build | IT architect (review) | Paddy (FDE), 2 engineers |
| Security review | CISO office | supports |

## Assumptions
Access to CLM-1998 test environment by week 2; SAP and ServiceNow sandboxes by week 3; 200 labeled historic claims by week 4.

## Change control
Changes to scope go through a written change request with impact on time and cost, approved by the sponsor.
