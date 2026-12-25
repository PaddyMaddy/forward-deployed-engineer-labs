# SPEC-015: Route triaged tickets to an assignment group

Status: Draft (waiting for the service desk lead)
Owner: Paddy

## Requirements
- REQ-1: network goes to "Network Operations", access to "Identity and Access", hardware to "End-User Computing",
  payroll to "HR Systems", everything else to "Service Desk".
- REQ-2: P1 tickets also notify "Major Incident Manager"; other priorities notify nobody.
- REQ-3: payroll tickets that mention salary or payslip are confidential.
- REQ-4: `route(text, affected_users=1)` returns `Route(group, notify, confidential)` and has no side effects.
