# A Scoping Workshop: RAID Log and PoC-to-Production Plan: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match BPMN tool as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Facilitate a scoping workshop and turn it into decisions, a scope statement, a RAID log and a staged plan with measurable gates.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `workshop/` | Agenda and notes |
| `scope/` | Scope statement |
| `raid/` | RAID log |
| `plan/` | Stage plan and Gantt |
| `tools/` | raid_report.py |
| `test_raid.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "TO-BE BPMN Swimlanes and a Value-vs-Risk Use-Case Matrix"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the agenda.
2. Read the notes and the decisions.
3. Read the scope statement.
4. Run the RAID report for two dates.
5. Read the stage plan; open the Gantt.
6. Run `pytest -q`.

## Expected output
```
$ python tools/raid_report.py raid/raid_log.csv 2026-12-16
RAID summary as of 2026-12-16
  Risks        Monitoring 1, Open 7
  Assumptions  Closed 1, Open 4
  Issues       Closed 1, Open 1
  Dependencies Open 4
Top risks (probability x impact):
  15  R-01 BAA late - Riley Bennett (sample)
  15  R-03 Amount misreads - Paddy
  12  R-02 Golden set too clean - Paddy
  12  R-07 Change resistance - Chris Walker (sample)
   9  R-05 CoreClaims peak load - Casey Nguyen (sample)
Overdue: none
Missing owner or due date: none
$ python tools/raid_report.py raid/raid_log.csv 2026-12-23 2027-01-11
RAID summary as of 2026-12-23
  Risks        Monitoring 1, Open 7
  Assumptions  Closed 1, Open 4
  Issues       Closed 1, Open 1
  Dependencies Open 4
Top risks (probability x impact):
  15  R-01 BAA late - Riley Bennett (sample)
  15  R-03 Amount misreads - Paddy
  12  R-02 Golden set too clean - Paddy
  12  R-07 Change resistance - Chris Walker (sample)
   9  R-05 CoreClaims peak load - Casey Nguyen (sample)
Overdue: A-02 (due 2026-12-22, Casey Nguyen (sample)), A-03 (due 2026-12-22, Jamie Foster (sample)), I-01 (due 2026-12-21, Casey Nguyen (sample)), D-03 (due 2026-12-22, Casey Nguyen (sample))
Missing owner or due date: none
Dependencies due after the milestone: D-01 (2027-01-15), D-04 (2027-03-10)
$ pytest -q
3 passed
```

## Troubleshooting
- ValueError on a date -> Dates in the RAID log must be YYYY-MM-DD
- A risk without probability -> Risks need probability and impact 1-5; assumptions, issues and dependencies leave them empty

## Try it yourself
- Close I-01 and D-03 and re-run the report for Dec 23.
- Add a stop rule for the production stage.

## What this lab covers
Facilitate a scoping workshop and turn it into decisions, a scope statement, a RAID log and a staged plan with measurable gates.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. RAID summary
2. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
