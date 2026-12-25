# Scope and Cost an AI Automation with a Pilot Plan: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Scope, estimate and cost a second AI automation on an existing platform, and write a pilot plan with gates.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `brief/` | The task |
| `starter/` | Templates |
| `final/` | Reference answer |
| `tools/` | BPMN, RAID and plan checks |
| `test_*.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Turn a Business Process into an AI Automation Opportunity" (prior auth discovery)
- The lectures "TO-BE BPMN Swimlanes and a Value-vs-Risk Use-Case Matrix", "A Scoping Workshop: RAID Log and PoC-to-Production Plan", "An INR and USD Cost Model, ROI, Estimate and Executive Narrative"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the brief.
2. Draw the TO-BE.
3. Estimate the work.
4. Fill the assumptions and run the cost model.
5. Write the RAID log.
6. Write the pilot plan and check it.
7. Compare with final/.

## Expected output
```
$ python final/model/estimate.py final/model/estimate.csv final/model/day_rates.csv
* P01 Extraction prompt and schema for prior auth fo E 7.2 d  effort 7.2 pd  $10,033
  P02 PA-required list and gold-card rules from plan E 6.2 d  effort 6.2 pd  $6,167
  P03 CoreClaims prior auth SOAP adapter             E 8.2 d  effort 8.2 pd  $8,167
* P04 Coordinator view in the workbench              E 5.3 d  effort 5.3 pd  $5,333
  P05 Golden set with clinical reviewers and evals   E 4.2 d  effort 4.2 pd  $5,833
* P06 UAT                                            E 5.0 d  effort 5.0 pd  $3,250
* P07 Go-live and hypercare                          E 9.7 d  effort 9.7 pd  $9,667
  P08 Engagement management                          E 25.0 d  effort 12.5 pd  $15,000
Critical path: P01 > P04 > P06 > P07
Duration 27.2 working days expected, 28.1 at 80% confidence
Effort 58.2 person-days; PaddyMaddy fees $63,450
$ python final/model/cost_model.py final/model/assumptions.csv out
Model cost per item                               $0.0105
Intake effort per item                            11.0 -> 3.25 min
Cost per item (people + run)                      $7.87 -> $4.33
One-time cost (incl. contingency)                 $130,468
Run cost over 36 months                           $319,027 (model tokens $2,027)
Benefit over 36 months                            $1,074,645
Net benefit                                       $625,150
NPV at 10.00%                                     $517,727
ROI over the horizon                              139.08%
Payback                                           month 9
Steady-state net benefit per month                $23,004
Sensitivity: straight-through 40% instead of 50%  net benefit $580,105, payback month 10
wrote out/summary.md and out/cost_model.xlsx
$ python tools/raid_report.py final/raid/raid_log.csv 2027-04-21
RAID summary as of 2027-04-21
  Risks        Open 3
  Assumptions  Open 2
  Issues       none
  Dependencies Open 2
Top risks (probability x impact):
  12  R-01 Handwritten clinical notes - Paddy
  10  R-03 Wrong PA-list rule - Utilization Management (sample)
   9  R-02 Reviewers bypass the summary - Dr. Morgan Hayes (sample)
Overdue: none
Missing owner or due date: none
$ python tools/check_plan.py starter/pilot_plan.md
4 gap(s):
  - only 0 success metric(s) (need at least 3)
  - section 'Entry criteria' is empty
  - section 'Exit criteria' is empty
  - section 'Stop rules' is empty
$ python tools/check_plan.py final/pilot_plan.md
PLAN OK
$ python tools/check_bpmn.py --xsd xsd final/process/to_be_priorauth.bpmn
OK   final/process/to_be_priorauth.bpmn: 12 nodes, 14 flows, 5 lanes (XSD valid)
$ pytest -q
4 passed
```

## Troubleshooting
- cost_model.py: KeyError -> Every key in the starter assumptions needs a value (adoption_ramp uses ';' between months)

## Try it yourself
- Price the clinical summary (O4) as a second stage and add it to the model.

## What this lab covers
Scope, estimate and cost a second AI automation on an existing platform, and write a pilot plan with gates.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. TO-BE process map
2. Estimate and cost model
3. RAID log
4. Pilot plan check (your starter first, then the reference)
5. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
