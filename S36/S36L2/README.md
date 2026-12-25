# TO-BE BPMN Swimlanes and a Value-vs-Risk Use-Case Matrix: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match BPMN tool as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Design the future process in BPMN swimlanes with clear automation points and human control, and choose use cases by value and risk.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `process/` | TO-BE definition, generated BPMN and notes |
| `analysis/` | Use-case scores and the generated matrix |
| `tools/` | BPMN generator and checks; matrix scoring |
| `test_*.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Effort and Error Baselines and AS-IS Workflow Mapping" (AS-IS map)
- The lecture "Scoping AI Solutions: TO-BE Design, Prioritization and Stages"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. View BPMN at https://demo.bpmn.io or in Camunda Modeler.

## Steps (same order as the video)
1. Generate and check the TO-BE map.
2. Open it in bpmn.io.
3. Read the notes.
4. Score the use cases and build the matrix.
5. Run `pytest -q`.

## Expected output
```
$ python tools/make_bpmn.py process/to_be_intake.json process/to_be_intake.bpmn
wrote process/to_be_intake.bpmn
$ python tools/check_bpmn.py --xsd xsd process/to_be_intake.bpmn
OK   process/to_be_intake.bpmn: 16 nodes, 17 flows, 5 lanes (XSD valid)
$ python tools/value_risk_matrix.py analysis/use_cases.csv analysis/value_risk_matrix.md
 1. UC01 value 4.25 risk 2.20  quick win      Classify documents and check completeness on arrival
 2. UC05 value 4.25 risk 2.60  quick win      Register clean claims in CoreClaims via SOAP
 3. UC03 value 3.75 risk 1.80  quick win      Validate member plan and coverage via PolicyAdmin
 4. UC04 value 3.50 risk 2.20  quick win      Detect duplicate claims across email and fax
 5. UC02 value 4.75 risk 3.00  strategic bet  Extract the 38 intake fields with confidence and source page
 6. UC07 value 3.25 risk 1.20  fill-in        Email the claimant the claim number at registration
 7. UC06 value 3.25 risk 2.00  fill-in        Draft deficiency emails from approved templates
 8. UC08 value 3.00 risk 4.00  avoid for now  Suggest ICD-10 codes to claims examiners
 9. UC09 value 3.00 risk 4.00  avoid for now  Score claims for fraud anomalies
10. UC10 value 3.00 risk 4.80  avoid for now  Decide claim settlement automatically
$ pytest -q
4 passed
```

## Troubleshooting
- A flow label is missing in the modeler -> Labels come from 'name' on flows; every flow leaving an exclusive gateway needs one (check_bpmn.py says which)

## Try it yourself
- Your task from the video: add a use case that flags claims whose itemized bill total does not match the claimed amount. Score it on all nine criteria, run the matrix and note its quadrant. If it is a quick win, add it to the TO-BE JSON, generate the BPMN again and run the checks.
- Raise UC09 (fraud) feasibility after a data review and see whether it moves quadrant.
- Add a timer event: chase missing documents after 7 days.

## What this lab covers
Design the future process in BPMN swimlanes with clear automation points and human control, and choose use cases by value and risk.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. TO-BE map
2. Matrix
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
