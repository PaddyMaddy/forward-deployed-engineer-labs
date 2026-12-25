# Pilot plan: prior authorization intake on ClaimPilot (v1.0, Apr 20, 2027)

## Scope
Expedited and standard PA requests for CMH's Medicare Advantage members from providers in Colorado (sample): about 30%
of volume. Rules (eligibility, PA-required list, gold-card providers), AI extraction with coordinator verification of
flagged fields, requests for information on arrival. Out: automatic determinations, clinical summaries (next stage), portals.

## Why now
CMS-0057-F requires decisions within 72 hours for expedited and 7 calendar days for standard requests for impacted
payers from Jan 1, 2026; CMH's own expedited target is 24 hours and it meets it for 12.0% of expedited requests. The
money case is positive (see `out/summary.md`), but the regulatory and provider-relationship case is the driver.

## Success metrics
| Metric | Baseline | Target | Measured by |
|---|---|---|---|
| Expedited decisions within 24 hours | 12.0% | 80% | UM module timestamps, weekly |
| Expedited decisions past 72 hours | 3 in 300 (sample) | 0 | UM module timestamps, weekly |
| Coordinator touch time per request | 11.0 min | 3.5 min | Workbench timestamps, weekly |
| Requests waiting for information | 35% | 20% | ClaimPilot, weekly |
| Requests sent back by reviewers | 4% | 1% | Reviewer send-back log, weekly |

## Entry criteria
- Golden set of 200 requests labeled by clinical reviewers; critical-field accuracy at least 95% and PA-list rule accuracy 100% on it.
- D-01 closed (UM module interface tested); security review passed; BAA coverage confirmed for the new data flow.

## Exit criteria
- Four consecutive weeks with expedited decisions within 24 hours at least 70%, none past 72 hours, and no request
  wrongly closed as "PA not required" by a rule.
- Coordinator touch time at most 4.0 minutes; reviewers rate the flow at least 4 of 5.

## Stop rules
- Any request wrongly closed as "PA not required" by a rule: pause that rule, revert to the manual check, root-cause within 24 hours.
- Any expedited decision past 72 hours caused by ClaimPilot: stop and review.
- Expedited decisions within 24 hours below the baseline for two weeks: stop and review.

## Timeline
| When | What |
|---|---|
| Weeks 1-4 | Build P01-P05 on the ClaimPilot platform |
| Week 5 | UAT with coordinators and clinical reviewers |
| Week 6 | Go-live (month 3 of the model), hypercare 2 weeks |
| Weeks 6-13 | Pilot KPIs weekly; steering decision in week 13 |
