# Support model and boundaries (signed Apr 15, 2027)

| Level | Who | Hours | Does | Does not |
|---|---|---|---|---|
| L1 | CMH service desk (ServiceNow group "ClaimPilot") | Mon-Sat 07:00-19:00 MT | Log, classify severity, password and access requests, known-error fixes from the runbook | Change configuration |
| L2 | CMH Claims Applications (2 engineers trained) | Mon-Sat 07:00-19:00 MT; on-call for Sev1 | Daily checks, routine tasks, restarts, watch-list updates, replay, first diagnosis | Change code, rules or prompts |
| L3 | PaddyMaddy (retainer) | Mon-Fri 08:00-17:00 MT; Sev1 on-call | Code, rules, prompts, model versions, evals, root-cause analysis | Operate CMH infrastructure; access production data without a ticket |

| Severity | Response (L3) | Target fix / workaround |
|---|---|---|
| Sev1 | 30 min | Workaround 4 h (kill switch counts as a workaround) |
| Sev2 | 2 h | 2 business days |
| Sev3 | 1 business day | Next release |
| Sev4 | 5 business days | Backlog |

RACI (R = does, A = accountable, C = consulted, I = informed)
| Activity | CMH Claims Ops | CMH IT Applications | CMH CISO | PaddyMaddy |
|---|---|---|---|---|
| Business rules content | A | I | C | R |
| Running the platform | I | A/R | C | C |
| Model and prompt changes | C | A | C | R |
| Access and roles | C | A/R | C | I |
| KPI reporting | A/R | I | I | C |
