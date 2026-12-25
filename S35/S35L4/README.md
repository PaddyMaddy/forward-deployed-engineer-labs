# Effort and Error Baselines and AS-IS Workflow Mapping: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Process-mapping tool as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Measure a manual process (effort, errors, turnaround, cost) and map it as BPMN, then write a problem statement with numbers instead of building the feature you were asked for.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client and project |
| `data/` | Samples (sample data) and parameters |
| `baseline_report.md` | Generated baseline |
| `process/` | AS-IS definition, generated BPMN and notes |
| `analysis/` | Five whys, MECE tree, problem statement |
| `tools/` | baseline, BPMN generator and checks |
| `test_*.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Discovery Interview and Mapping the Nouns and Verbs" (discovery)
- The lecture "Problem Analysis: Problem vs Feature, Five Whys and MECE Trees" (problem analysis theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Open BPMN files at https://demo.bpmn.io (no account) or in Camunda Modeler.

## Steps (same order as the video)
1. Run the baseline.
2. Generate and check the AS-IS BPMN; validate it against the XSD.
3. Open it in bpmn.io and follow each lane.
4. Read the notes and the problem statement.
5. Run `pytest -q`.

## Expected output
```
$ python tools/baseline.py data/params.json data/time_motion_2026-12-08.csv data/qa_sample_2026-11.csv data/tat_sample_2026-11.csv
# AS-IS baseline: Paper and PDF claim intake (Cascade Mutual Health (sample))

Samples: time-and-motion 120 claims, QA 400 claims, turnaround 600 claims

Measure Value
Average handling time 14.00 min (median 13.95, p90 17.5)
Step: open download 1.36 min
Step: rename file 0.99 min
Step: completeness 1.78 min
Step: policy lookup 1.59 min
Step: duplicate check 1.36 min
Step: keying 5.50 min
Step: register update 0.59 min
Step: deficiency letter 0.83 min
Claims with a critical keying error 6.5% (rework 25.0 min each)
Fields most often wrong claimed_amount (12), member_id (5), discharge_date (5), total_charges (4), admission_date (3)
Turnaround (business days) median 2.6, p90 5.0; within target (at most 1 business days): 16.3%
Incomplete at first submission 22.0%
Intake effort per month 4200.0 hours = $151,200
Rework per month 487.5 hours = $17,550
Total people cost per month $168,750
Cost per claim $9.38
$ python tools/make_bpmn.py process/as_is_intake.json process/as_is_intake.bpmn
wrote process/as_is_intake.bpmn
$ python tools/check_bpmn.py process/as_is_intake.bpmn
OK   process/as_is_intake.bpmn: 19 nodes, 21 flows, 5 lanes
$ python tools/check_bpmn.py --xsd xsd process/as_is_intake.bpmn
OK   process/as_is_intake.bpmn: 19 nodes, 21 flows, 5 lanes (XSD valid)
$ pytest -q
6 passed
```

## Troubleshooting
- validate_bpmn_xsd.py cannot download -> It needs internet once to fetch the OMG XSD files into ./xsd; check_bpmn.py works offline
- The diagram opens with overlapping boxes -> Change 'col' or 'dy' in the JSON and generate again, or move shapes in the modeler

## Try it yourself
- Your task from the video: add a month-end scenario (three times the volume for four days) to the parameters and work out the extra intake hours. Then add the file-locking wait of the spreadsheet register as a step in the process JSON, generate the BPMN again and run both checks.
- Add the 'two members in one email' exception to the map.
- Change claims_per_month to 21,000 (month-end season) and compare the cost.

## What this lab covers
Measure a manual process (effort, errors, turnaround, cost) and map it as BPMN, then write a problem statement with numbers instead of building the feature you were asked for.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Baseline
2. AS-IS map
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
