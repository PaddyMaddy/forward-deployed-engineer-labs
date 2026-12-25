# Go-live plan: PriorAuth on ClaimPilot (Monday Jun 21, 2027, pilot intake team)

## Readiness
`python tools/readiness.py final/go_live_checklist.csv 2027-06-19` must print GO (all mandatory items done).

## Cutover (requests arrive around the clock: go-live at the quietest hour, times MT)
| Time | Step | Owner |
|---|---|---|
| 06:00 | Go / no-go call | Paddy, Taylor Brooks (sample) |
| 06:15 | Route pilot providers' PA requests to ClaimPilot | Casey Nguyen (sample) |
| 06:30 | First 5 requests watched live; nurses confirm summaries | Paddy, Dr. Morgan Hayes (sample) |
| 07:00 | Day shift starts with champions on the floor | Taylor Brooks (sample) |
| 18:00 | Day-1 report: requests, expedited decisions within 24 hours, incidents | Maddy |

## Rollback triggers
A request wrongly closed as "PA not required" by a rule; a summary with a recommendation reaching a reviewer; any
expedited decision past the 72-hour CMS-0057-F limit caused by ClaimPilot; expedited decisions within 24 hours below
the baseline (12.0%) for a full day. Action: kill switch to manual, as in the ClaimPilot rollback plan.

## Hypercare (Jun 21 - Jul 4, 2027)
Daily 09:30 call (15 minutes); PaddyMaddy on call around the clock for Sev1; exit decision on 4 July using `tools/hypercare_report.py`.
