# Writing UAT Scenarios and Triaging Defects: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Test management sheet as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run user acceptance testing that ends in a defensible go / no-go: scenarios from acceptance criteria, two cycles, severity-based triage and clear exit rules.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `uat/` | Criteria, severity guide, scenarios, results of two cycles, defects |
| `tools/` | uat_report.py, uat_workbook.py |
| `test_uat.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Writing a BRD for an AI Automation" (acceptance criteria)
- The lecture "UAT for AI Solutions: Scenarios, Criteria and Defect Triage"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the criteria and the severity guide.
2. Read the scenarios.
3. Build and open the workbook.
4. Run the cycle 1 report; read the triage decisions.
5. Run the cycle 2 report.
6. Run `pytest -q`.

## Expected output
```
$ python tools/uat_workbook.py uat out/uat_workbook.xlsx
wrote out/uat_workbook.xlsx
$ python tools/uat_report.py uat 1 2027-03-05
UAT cycle 1 as of 2027-03-05: Blocked 1, Fail 7, Not run 1, Pass 11 (pass rate 55.0%)
P1 not passed: UAT-03, UAT-06, UAT-07, UAT-13, UAT-16
Open defects: S1 1 (DEF-01), S2 3 (DEF-02, DEF-03, DEF-04), S3 2 (DEF-05, DEF-06), S4 1 (DEF-07)
  FAIL  all P1 passed
  FAIL  at least 95% passed
  FAIL  no open S1/S2
  FAIL  open S3 at most 5 with workaround
UAT EXIT: NO-GO
$ python tools/uat_report.py uat 2 2027-03-12
UAT cycle 2 as of 2027-03-12: Fail 1, Pass 19 (pass rate 95.0%)
P1 not passed: none
Open defects: S1 0, S2 0, S3 1 (DEF-06), S4 1 (DEF-07)
  pass  all P1 passed
  pass  at least 95% passed
  pass  no open S1/S2
  pass  open S3 at most 5 with workaround
UAT EXIT: GO
$ pytest -q
3 passed
```

## Troubleshooting
- The workbook drop-downs do not show in LibreOffice -> Click the cell; LibreOffice shows the list arrow only on the selected cell

## Try it yourself
- Your task from the video: add a 21st scenario for a claim whose policy number does not exist, with a priority, preconditions, test data and an expected result. Add a cycle two result where it fails, log a defect, run the report and decide whether exit still holds.
- Reopen DEF-05 in defects.csv (clear closed_on) and see the exit decision change.
- Add a scenario for the 18-hour expedited alert (prior auth) style SLA check.

## What this lab covers
Run user acceptance testing that ends in a defensible go / no-go: scenarios from acceptance criteria, two cycles, severity-based triage and clear exit rules.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Workbook
2. UAT reports
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- The insurer's testers working through cycle 1 over five days cannot be staged
- The daily triage meetings over two weeks cannot be staged
- Cycle 2 testing by the insurer's testers

See `CHANGES.md` for what was corrected compared with the first version of these files.
