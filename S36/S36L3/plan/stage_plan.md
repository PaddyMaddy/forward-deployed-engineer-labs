# Stage plan: ClaimPilot from PoC to production (v1.0, Dec 16, 2026)

Owner: Paddy (Lead FDE, PaddyMaddy)

| Stage | When | Scope | Entry criteria | Exit criteria (all must hold) | Go / no-go |
|---|---|---|---|---|---|
| PoC | Jan 11 - Feb 5, 2027 | UC01-UC04 offline on 1,000 historical claims (golden set) | SOW signed; A-03 confirmed; test tenant access (I-01) | Critical-field accuracy at least 95% on the golden set; straight-through candidates at least 50%; model and OCR cost per claim at most $0.05; R-01 decided | Alex Rivera + Paddy, Feb 5, 2027 |
| Pilot build | Feb 8 - Mar 12, 2027 | UC05-UC07, workbench, dashboard; deployment sprint; UAT | PoC exit met; D-01..D-03 closed | UAT exit criteria met (no open S1/S2 defects); load test 400/hour passed; security review passed (D-04) | Go / no-go board, Mar 17, 2027 |
| Pilot live | Mar 22 - May 16, 2027 | Denver and Austin teams, 40% of volume | Go / no-go passed; runbooks and training done | 8 weeks: intake effort at most 5 min per claim; error rate at most 1.5%; p90 turnaround at most 1 business day; reviewer satisfaction at least 4/5 | Steering, May 20, 2027 |
| Production | From May 24, 2027 | All regions, 100% of volume | Pilot exit met; support model signed | Monthly KPIs within targets for 3 months; handover complete | Quarterly operations review |

Stop rules: if the PoC misses accuracy by more than 3 points after one improvement round, stop and re-scope. If pilot
error rate is above the AS-IS 6.5% for two weeks running, return to manual intake (rollback plan) and review.
