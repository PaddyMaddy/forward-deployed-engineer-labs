# GenAI architecture review: ClaimPilot (Dec 18, 2026)

| | |
|---|---|
| Scope | HLD v1.0, LLD v1.0 (OpenAPI, schema, sequences, agent policy), ADR-0001 to ADR-0006 |
| Board (sample) | Riley Bennett (chair, Enterprise Architect), Sam Carter (CISO), Casey Nguyen (IT Applications), Jamie Foster (HIPAA Privacy Officer) |
| Presenters | Paddy (Lead FDE), Maddy (Engagement lead), PaddyMaddy |
| Method | `review/genai_architecture_review_checklist.md`, 90 minutes, findings logged live |

## Decisions
- ADR-0001, 0003, 0004, 0005 accepted as written.
- ADR-0002 accepted **with a condition**: signed BAA with US-only processing by Jan 15, 2027 (finding F-02).
- ADR-0006 stays proposed (phase 2).

## Findings
10 findings: 3 High, 5 Medium, 2 Low (`review/review_2026-12-18_findings.csv`). Highs: prompt injection (F-01),
BAA and data location (F-02), duplicate registration on retry (F-04).

## Outcome
**Approved with conditions.** Build may start on Jan 11, 2027. The three High findings must be closed before UAT
entry (Mar 1, 2027); the board checks them at the go / no-go on Mar 17, 2027.
