# Rollback plan: ClaimPilot pilot go-live (Mar 22, 2027)

## Triggers (any one, decided by the go-live lead with the process owner)
| Trigger | Measured by | Threshold |
|---|---|---|
| Wrong money or wrong member registered | QA sample, reviewer reports, reconciliation | 1 confirmed case (S1) without a same-day fix |
| Error rate | Daily QA sample of 100 claims | above 6.5% (the AS-IS level) for 2 days |
| Registration failures | `coreclaims.failed` events | more than 5% of claims for 2 hours |
| Data protection | Any personal data outside the agreed systems | 1 case |
| Availability | Workbench or API down | more than 2 hours in business hours |

## Decision
Go-live lead: Paddy. Decision with Alex Rivera (sample); inform Jordan Lee (sample) and Casey Nguyen (sample) within 30 minutes.

## Steps (rollback to manual intake)
| T+ | Step | Who |
|---|---|---|
| 0 min | Set intake mode to manual (kill switch, admin role); confirm new claims land in the manual queue | Paddy |
| 5 min | Tell intake team leads; standby assistants start manual intake from the queue | Chris Walker (sample) |
| 15 min | Stop the registration adapter after in-flight messages finish; park the queue | Lena (sample) |
| 30 min | Run `tools/reconcile.py` for today: list claims registered by ClaimPilot, missing, or with mismatched amounts | Marcus (sample) |
| 60 min | Correct mismatches in CoreClaims (CMH process, four-eyes); log each in the incident | Chris Walker (sample) |
| 2 h | Incident report draft; decide fix-forward plan or stay manual | Paddy, Alex Rivera (sample) |

## What does not need rolling back
CoreClaims data model (unchanged); claims registered correctly stay registered; documents stay in the document store.

## Re-entry
Back to auto mode only after the root cause is fixed, the eval gate passes and 50 claims run in shadow mode
(processed but not registered) match the manual result.
