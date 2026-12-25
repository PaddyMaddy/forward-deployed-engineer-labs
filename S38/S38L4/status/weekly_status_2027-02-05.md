# ClaimPilot weekly status: week ending 2027-02-05

**Overall: Amber** (schedule Amber, scope Green, risk Amber)

## Sprint
CP Sprint 2: 21 of 23 committed points done; velocity 21. Goal: PoC readout: 1,000 past claims scored; review screen mock.

## Milestones
| Id | Milestone | Baseline | Forecast | Slip (business days) |
|---|---|---|---|---|
| M1 | SOW signed | 2026-12-23 | 2026-12-23 | done |
| M2 | PoC exit (go / no-go) | 2027-02-05 | 2027-02-05 | done |
| M3 | UAT start | 2027-03-01 | 2027-03-03 | 2 |
| M4 | Go / no-go for the pilot | 2027-03-17 | 2027-03-17 | 0 |
| M5 | Pilot go-live | 2027-03-22 | 2027-03-22 | 0 |
| M6 | Pilot steering decision | 2027-05-20 | 2027-05-20 | 0 |

## Decisions this week
- DEC-09 (2027-02-05): PoC exit met (96.4% critical-field accuracy on 1000 claims; 58% straight-through candidates; $0.0068 model cost per claim): start pilot build - Alex Rivera and Jordan Lee (sample)
- DEC-10 (2027-02-05): CR-002 dashboard export approved and absorbed in sprint 3 - Alex Rivera (sample)

## Change requests
- CR-001 Claimant SMS on registration: Deferred (Phase 2: needs an SMS gateway contract)
- CR-002 Export dashboard to Excel: Approved (Absorbed in sprint 3 as CP-31 (1 point))
- CR-003 Flag room and board days above the length of stay: Pending decision

## Top risks
- R-03 Amount misreads (score 15) - Paddy: Cross-checks; amounts below 0.95 always reviewed
- R-07 Change resistance (score 12) - Chris Walker (sample): COO message on redeployment sent Feb 1
- R-05 CoreClaims peak load (score 9) - Casey Nguyen (sample): Load test planned Feb 24

## Asks of CMH
- Decide CR-003 (Flag room and board days above the length of stay): impact 5 days, $5,000, 2 days to the schedule unless traded
- Close I-03 ServiceNow test instance (due 2027-02-03, Casey Nguyen (sample))
