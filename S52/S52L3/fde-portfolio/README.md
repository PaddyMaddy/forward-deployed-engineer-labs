# Paddy - Forward Deployed Engineer portfolio

I build AI systems inside enterprises: next to legacy systems, under security review, with evidence that they work.
All client names and data in this repository are samples; the code is mine.

## Projects
| Project | Problem | What I built | Evidence |
|---|---|---|---|
| [Knowledge copilot](docs/case-studies/knowledge-copilot.md) | Staff could not find policy answers; HR data must stay private | Hybrid RAG with ACLs, Entra ID SSO, citations, abstention | [Eval report](docs/eval-reports.md#knowledge-copilot) |
| [Invoice document AI](docs/case-studies/invoice-docai.md) | AP re-typed every invoice | Extraction + validation + human review + SAP posting | [Pilot report](docs/eval-reports.md#invoice-docai) |
| [IT-ops agent team](docs/case-studies/itops-agents.md) | Incidents waited for triage | LangGraph team, MCP for ServiceNow, A2A hand-off, red team | [Red-team report](docs/eval-reports.md#itops-agents) |
| [Claims modernization](docs/case-studies/claims-modernization.md) | 11 days per simple claim, legacy core | Strangler facade, AI intake, RBAC, AKS, go-live gate | [Eval report](docs/eval-reports.md#claims-modernization) |

## How I work
1. Discovery with the people who do the work; numbers before ideas
2. A design pack the client signs (BRD, TDD, AI spec, ADRs)
3. Evidence gates: evals, parity, red team, UAT, go/no-go
4. Handover so the client runs it without me

## Talks
- [From 11 days to 1 hour: modernizing auto claims with AI](talks/claims-architecture-talk.md)

## Contact
lead-engineer@example.com
