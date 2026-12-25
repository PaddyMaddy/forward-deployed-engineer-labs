# Client Delivery Simulation: One Full Sprint to Demo: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Jira or GitHub Projects, Templates as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run a complete client sprint on paper: plan to capacity, handle a blocker and added scope, demo, collect feedback, run the retro and update the client.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `brief/` | The task |
| `kit/` | Candidates, availability, history, events |
| `tools/` | capacity.py, sprint_sim.py |
| `starter/` | Templates |
| `final/` | Reference answer |
| `test_minilab.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Backlog, User Stories and Scrum Ceremonies in Jira", "Client Demos, Change Requests and Status Reports"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Plan to capacity.
2. Replay the events.
3. Write the stand-up notes for days 2 and 5.
4. Plan the review; log feedback.
5. Run the retro; write the client update.
6. Compare with final/.

## Expected output
```
$ python tools/capacity.py kit/team_availability.csv kit/history.json kit/sprint3_candidates.csv final/sprint3_plan.csv
28 developer days x 0.7 x 1.20 points per ideal day = capacity 23 points
  commit CP-29   3  Page references in extraction output (CP-11 remainder)
  commit CP-18   8  CoreClaims registration with idempotency
  commit CP-19   3  ServiceNow incident when retries are exhausted
  commit CP-20   3  Review queue
  commit CP-26   2  Kill switch to manual intake
  commit CP-27   3  Deficiency email from approved templates
  commit CP-31   1  Dashboard export to Excel (CR-002)
  skip   CP-21   8  Field beside the page (does not fit: split or next sprint)
  skip   CP-23   5  Operations dashboard (does not fit: split or next sprint)
committed 23 of 23
$ python tools/sprint_sim.py final/sprint3_plan.csv kit/sprint3_events.csv "CP Sprint 3" final/sprint3_report.md
# CP Sprint 3: sprint report (generated)

- Committed 23 points; added during the sprint 2; done 22 (velocity)
- Done of committed: 20 (87.0%)
- Blocked: CP-18 2 day(s)
- Carried over: CP-27 Deficiency email from approved templates (3)
burndown: [23, 22, 22, 19, 19, 21, 18, 15, 13, 5, 3]
$ pytest -q
2 passed
```

## Troubleshooting
- KeyError in sprint_sim.py -> An event names a story that is not in your plan: add it as 'added' or fix the key

## Try it yourself
- Lower Marcus's availability to 6 days and re-plan.
- Add a 'removed' event for CP-27 on day 6 and compare the burndown.

## What this lab covers
Run a complete client sprint on paper: plan to capacity, handle a blocker and added scope, demo, collect feedback, run the retro and update the client.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Plan
2. Replay the sprint
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Jira board (To do / In progress / Done, day 1 card move): the lab has no Jira site or Atlassian account
- Jira board, CP-18 blocked flag on day 2: no Jira site in the lab
- Jira sprint report asterisk for added work: no Jira site and no sprint history in the lab

See `CHANGES.md` for what was corrected compared with the first version of these files.
