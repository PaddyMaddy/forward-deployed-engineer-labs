# AI Go-Live: UAT, Defect Log, Go-Live Plan, Hypercare Report: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Runbook templates, Templates, Test management sheet as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run an AI production go-live end to end: UAT and defect log, readiness and go-live plan, hypercare and its exit decision.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `brief/` | The task |
| `uat/, golive/, hypercare/` | Sample data |
| `tools/` | Reports |
| `final/` | Reference answer |
| `test_minilab.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Writing UAT Scenarios and Triaging Defects", "A Go-Live Checklist, Rollback Plan and Incident Drill", "Runbooks, Handover Docs and KPI and ROI Tracking"
- The lecture "From Business Requirement to BRD, TDD and AI Specification" (prior auth BRD)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run both UAT reports and decide.
2. Run readiness and write the go-live plan.
3. Run the hypercare report for 4 July and for 28 June.
4. Write the exit note; compare with final/.

## Expected output
```
$ python tools/uat_report.py uat 1 2027-06-09
UAT cycle 1 as of 2027-06-09: Fail 3, Pass 3 (pass rate 50.0%)
P1 not passed: PA-UAT-03, PA-UAT-07, PA-UAT-08
Open defects: S1 1 (PD-01), S2 2 (PD-02, PD-03), S3 0, S4 1 (PD-04)
  FAIL  all P1 passed
  FAIL  at least 95% passed
  FAIL  no open S1/S2
  pass  open S3 at most 5 with workaround
UAT EXIT: NO-GO
$ python tools/uat_report.py uat 2 2027-06-18
UAT cycle 2 as of 2027-06-18: Pass 10 (pass rate 100.0%)
P1 not passed: none
Open defects: S1 0, S2 0, S3 0, S4 1 (PD-04)
  pass  all P1 passed
  pass  at least 95% passed
  pass  no open S1/S2
  pass  open S3 at most 5 with workaround
UAT EXIT: GO
$ python tools/readiness.py golive/go_live_checklist.csv 2027-06-19
Mandatory items done: 8/8 (100.0%)
GO
$ python tools/hypercare_report.py hypercare/incidents.csv hypercare/daily_kpi.csv 0.80 2027-07-04 my_hypercare_report.md
# Hypercare report as of 2027-07-04 (generated)

| Severity | Incidents | Mean time to acknowledge | Mean time to resolve |
|---|---|---|---|
| Sev1 | 1 | 7 min | 2.6 h |
| Sev2 | 2 | 16 min | 2.2 h |
| Sev3 | 4 | 539 min | 39.8 h |
| Sev4 | 1 | 1440 min | 72.0 h |

SLA breaches: none

Expedited decisions within 24 hours, daily: 52%, 49%, 61%, 66%, 69%, 71%, 75%, 77%, 80%, 81%, 83%, 83%, 84%, 86%

## Exit checks
- met: no Sev1 in the last 7 days
- met: no open Sev1/Sev2
- met: KPI at or above 0.80 for 5 days

**Hypercare exit: GO**
$ python tools/hypercare_report.py hypercare/incidents.csv hypercare/daily_kpi.csv 0.80 2027-06-28 my_hypercare_report_early.md
# Hypercare report as of 2027-06-28 (generated)

| Severity | Incidents | Mean time to acknowledge | Mean time to resolve |
|---|---|---|---|
| Sev1 | 1 | 7 min | 2.6 h |
| Sev2 | 2 | 16 min | 2.2 h |
| Sev3 | 3 | 683 min | 48.5 h |
| Sev4 | 1 | 1440 min | 72.0 h |

SLA breaches: none

Expedited decisions within 24 hours, daily: 52%, 49%, 61%, 66%, 69%, 71%, 75%, 77%

## Exit checks
- NOT met: no Sev1 in the last 7 days
- met: no open Sev1/Sev2
- NOT met: KPI at or above 0.80 for 5 days

**Hypercare exit: NO-GO**
$ pytest -q
3 passed
```

## Troubleshooting
- Hypercare exit differs from final/ -> Check the as-of date: incidents and days after it are ignored

## Try it yourself
- Add a Sev2 on 3 July that is still open and run the report again.

## What this lab covers
Run an AI production go-live end to end: UAT and defect log, readiness and go-live plan, hypercare and its exit decision.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. UAT
2. Go-live readiness
3. Hypercare
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
