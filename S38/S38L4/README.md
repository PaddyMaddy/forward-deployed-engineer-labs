# Client Demos, Change Requests and Status Reports: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Templates as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run client demos that produce decisions, manage scope with change requests, and report status from data, not from memory.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `demo/` | Demo script and feedback log |
| `change/` | Change request log and CR-003 |
| `decisions/` | Decision log |
| `data/` | Milestones, RAID, sprint summary |
| `status/` | Generated weekly status and the executive update |
| `tools/` | status_report.py |
| `test_status.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Backlog, User Stories and Scrum Ceremonies in Jira"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the demo script.
2. Read the feedback log and see where each item went.
3. Read CR-003.
4. Generate the weekly status.
5. Read the executive update.
6. Run `pytest -q`.

## Expected output
```
$ python tools/status_report.py 2027-02-05 data change decisions status/weekly_status_2027-02-05.md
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
$ pytest -q
3 passed
```

## Troubleshooting
- Status is Green but you expected Amber -> Check the forecast dates in milestones.csv and the open risks' scores

## Try it yourself
- Record the CR-003 decision (option 2) and regenerate the status for Feb 12.
- Write the CR for CP-34 (kill switch reason) yourself.

## What this lab covers
Run client demos that produce decisions, manage scope with change requests, and report status from data, not from memory.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Weekly status
2. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- The client review is a simulated video call with six sample client people
- Same simulated video call (review screen mock beside the page image)

See `CHANGES.md` for what was corrected compared with the first version of these files.
