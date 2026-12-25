# Runbooks, Handover Docs and KPI and ROI Tracking: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Templates as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make an AI deployment run without you: people trained and on board, runbooks and support boundaries clear, handover complete, and value measured against the business case.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `handover/` | Runbook, support model, KT plan, training plan, handover checklist |
| `kpi/` | Weekly KPIs (sample data), parameters, generated report |
| `tools/` | kpi_tracker.py |
| `test_kpi.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Go-Live Checklist, Rollback Plan and Incident Drill"
- The lecture "Change Management and Handover in Legacy Workforces"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the training and change plan.
2. Read the runbook and the support model.
3. Read the KT plan and handover checklist.
4. Run the KPI tracker and read the exit checks.
5. Run `pytest -q`.

## Expected output
```
$ python tools/kpi_tracker.py kpi/weekly_kpis.csv kpi/params.json kpi/kpi_report.md
# ClaimPilot pilot KPIs (generated)

| Week | Claims | Adoption | Straight-through | Effort (min) | Errors | p90 (days) | Saving / claim | Net saving |
|---|---|---|---|---|---|---|---|---|
| 2027-03-22 | 1642 | 72% | 38% | 7.9 | 2.9% | 1.8 | $4.20 | $965 |
| 2027-03-29 | 1668 | 86% | 44% | 6.6 | 2.2% | 1.4 | $5.08 | $3,294 |
| 2027-04-05 | 1655 | 93% | 49% | 5.6 | 1.8% | 1.1 | $5.74 | $4,842 |
| 2027-04-12 | 1690 | 96% | 53% | 5.0 | 1.6% | 1.0 | $6.13 | $5,953 |
| 2027-04-19 | 1671 | 97% | 55% | 4.7 | 1.4% | 0.9 | $6.34 | $6,284 |
| 2027-04-26 | 1702 | 98% | 57% | 4.5 | 1.3% | 0.9 | $6.48 | $6,808 |
| 2027-05-03 | 1684 | 98% | 58% | 4.4 | 1.2% | 0.8 | $6.55 | $6,818 |
| 2027-05-10 | 1697 | 98% | 59% | 4.3 | 1.2% | 0.8 | $6.61 | $7,001 |

## Pilot exit (last four weeks)
- met: intake effort (last 4 weeks) = 4.48
- met: error rate (last 4 weeks) = 1.28
- met: turnaround p90 (last 4 weeks) = 0.85
- met: reviewer satisfaction (latest) = 4.3
- met: no Sev1 in the pilot = 0

Savings over 8 weeks: $73,965 (plan $89,600, 82.6% of plan); net of pilot run cost: $41,965.
PILOT EXIT: MET
$ pytest -q
2 passed
```

## Troubleshooting
- Savings look low against plan -> The plan assumed a faster ramp; read week-by-week adoption before judging

## Try it yourself
- Add a week 9 with a drop in adoption and see what the tracker says.
- Add a KPI for override rate per field and a target.

## What this lab covers
Make an AI deployment run without you: people trained and on board, runbooks and support boundaries clear, handover complete, and value measured against the business case.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. KPI report
2. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Reviewer training is a two-hour class with the insurer's reviewers, drawn with sample people
- Same simulated training session (correction with a reason, champions volunteer)
- The shadowed support week runs over a calendar week with the insurer's engineers, sample people
- The independent support week, same reason

See `CHANGES.md` for what was corrected compared with the first version of these files.
