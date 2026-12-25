# A USD Cost Model, ROI, Estimate and Executive Narrative: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Spreadsheet cost model as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build a defensible AI business case in US dollars: metrics, estimate, token and run costs, ROI, payback, and the story for executives.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `docs/` | Success metrics, executive narrative, demo plan |
| `model/` | Estimate, assumptions, cost model, formula evaluator |
| `out/` | Generated summary (the .xlsx appears here when you run the model) |
| `test_*.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Effort and Error Baselines and AS-IS Workflow Mapping" (baseline)
- The lectures "TO-BE BPMN Swimlanes and a Value-vs-Risk Use-Case Matrix", "A Scoping Workshop: RAID Log and PoC-to-Production Plan"
- The lecture "The AI Business Case: Metrics, ROI and Estimation" (business case theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Check the token prices in model/assumptions.csv against the provider's pricing page on the day you send the business case, and keep the date in the source column.

## Steps (same order as the video)
1. Read the success metrics.
2. Run the estimate.
3. Read every assumption and its source.
4. Run the cost model; open out/cost_model.xlsx.
5. Change an assumption in the workbook and see the effect.
6. Read the narrative and the demo plan.
7. Run `pytest -q`.

## Expected output
```
$ python model/estimate.py model/estimate.csv model/day_rates.csv
* T01 Mobilise: environments and access              E 3.3 d  effort 3.3 pd  $4,667
  T02 Golden set: sample mask and label 1000 claims  E 8.3 d  effort 8.3 pd  $8,333
* T03 Ingestion: Graph mailbox and mailroom uploads  E 7.2 d  effort 7.2 pd  $7,167
  T04 OCR container and document classification      E 8.7 d  effort 8.7 pd  $8,667
  T05 Extraction prompt schema and escalation        E 10.7 d  effort 10.7 pd  $14,933
  T06 Rules engine and 14 business rules             E 7.2 d  effort 7.2 pd  $7,167
  T07 Adapters: PolicyAdmin CoreClaims SOAP ServiceN E 12.7 d  effort 12.7 pd  $12,667
* T08 Review workbench and dashboard                 E 10.5 d  effort 10.5 pd  $10,500
  T09 Eval harness and CI gate                       E 5.3 d  effort 5.3 pd  $7,467
* T10 Security review and fixes                      E 6.7 d  effort 6.7 pd  $9,333
* T11 Load and performance test                      E 4.3 d  effort 4.3 pd  $2,817
* T12 UAT support (two cycles)                       E 10.0 d  effort 10.0 pd  $6,500
  T14 Training and change management                 E 5.3 d  effort 5.3 pd  $6,400
* T13 Go-live and hypercare                          E 20.0 d  effort 40.0 pd  $40,000
  T15 Engagement management and reporting            E 60.0 d  effort 30.0 pd  $36,000
Critical path: T01 > T03 > T08 > T10 > T11 > T12 > T13
Duration 62.0 working days expected, 64.0 at 80% confidence
Effort 170.2 person-days; PaddyMaddy fees $182,617
$ python model/cost_model.py model/assumptions.csv out
Model cost per item                               $0.0068
Intake effort per item                            14.0 -> 4.00 min
Cost per item (people + run)                      $9.38 -> $4.47
One-time cost (incl. contingency)                 $382,510
Run cost over 36 months                           $852,427 (model tokens $3,427)
Benefit over 36 months                            $3,402,000
Net benefit                                       $2,167,063
NPV at 10.00%                                     $1,771,731
ROI over the horizon                              175.48%
Payback                                           month 12
Steady-state net benefit per month                $88,309
Sensitivity: straight-through 50% instead of 60%  net benefit $2,015,863, payback month 12
wrote out/summary.md and out/cost_model.xlsx
$ pytest -q
7 passed
```

## Troubleshooting
- ModuleNotFoundError: openpyxl -> Install the requirements
- Numbers differ from the video -> You changed an assumption or a price; the test pins the sample values

## Try it yourself
- Your task from the video: set the infrastructure cost to 18,000 dollars a month and the escalation rate to 30 percent, run the model and note the net benefit, ROI and payback. Then write one sentence for the executive summary on which change mattered more, and why.
- Set stp_rate to 0.45 and find the payback month.
- Add a 10% annual volume growth column to the model.

## What this lab covers
Build a defensible AI business case in US dollars: metrics, estimate, token and run costs, ROI, payback, and the story for executives.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Estimate
2. Cost model and workbook
3. The common error: every claim from month one (no adoption ramp)
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
