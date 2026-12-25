# The Executive Close-Out Demo: Outcome, Evidence, Next Steps: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Templates as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Close an engagement with executives: outcome first, every number backed by evidence, honest about gaps, ending in a clear decision.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `closeout/` | Business case numbers, evidence pack, deck outline, risks, run sheet, decision record |
| `kpi/, uat/` | The data behind the evidence |
| `tools/` | evidence_pack.py and the tools it uses |
| `test_closeout.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Runbooks, Handover Docs and KPI and ROI Tracking"
- The lecture "An INR and USD Cost Model, ROI, Estimate and Executive Narrative" (business case)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Generate the evidence pack.
2. Read the deck outline and check each number against the pack.
3. Read the risks, the run sheet and the decision record.
4. Run `pytest -q`.

## Expected output
```
$ python tools/evidence_pack.py kpi/weekly_kpis.csv kpi/params.json uat closeout/business_case.json closeout/evidence_pack.md
# Close-out evidence pack (generated)

| Claim on the slide | Value | Source | How |
|---|---|---|---|
| Intake effort per claim | 14.0 -> 4.48 min | kpi/weekly_kpis.csv, last 4 weeks average | workbench timestamps + week-4 time study |
| Critical keying error rate | 6.5% -> 1.28% | kpi/weekly_kpis.csv, CMH QA sample 200 claims a week | QA by CMH, not PaddyMaddy |
| Turnaround p90 | 5.0 -> 0.85 business days | kpi/weekly_kpis.csv | CoreClaims + ClaimPilot timestamps |
| Straight-through rate | 38% (week 1) -> 59% (week 8) | kpi/weekly_kpis.csv | ClaimPilot database |
| Reviewer satisfaction | 4.3 of 5 | Survey week 8 (14 of 16 responded) | M8 |
| UAT | 19 of 20 scenarios passed in cycle 2; open S1/S2: none | uat/results_cycle2.csv, uat/defects.csv | uat_report.py |
| Pilot savings (8 weeks) | $73,965 (82.6% of plan), net of run cost $41,965 | kpi_tracker.py | claims x adoption x (baseline - actual cost per claim) |
| Saving per claim now | $6.50 | last 4 weeks | baseline $9.38 per claim |
| Full-scale benefit per month (projection) | $111,065 vs plan $115,425 (96.2%) | 18,000 claims x 95% x saving per claim now | assumes pilot performance holds at scale (risk: other regions' document mix) |
| Business case (approved Dec 2026) | net $2,167,063 over 36 months, payback month 12, ROI 175.48% | Business case v1.0, out/summary.md | USD cost model |
$ pytest -q
2 passed
```

## Troubleshooting
- A number on the deck is not in the pack -> Add its source to evidence_pack.py or remove it from the deck

## Try it yourself
- Write slide 5 for Finance as a one-line bridge from plan to actual (ramp, volume, cost per claim).
- Draft the one-page email that goes out after the meeting.

## What this lab covers
Close an engagement with executives: outcome first, every number backed by evidence, honest about gaps, ending in a clear decision.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Evidence pack
2. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- The close-out meeting with six of the insurer's executives cannot be staged
- Same simulated meeting (Maddy opens, Paddy runs three claims live in a masked production view that does not exist)
- Same simulated meeting (finance question, decisions read back)

See `CHANGES.md` for what was corrected compared with the first version of these files.
