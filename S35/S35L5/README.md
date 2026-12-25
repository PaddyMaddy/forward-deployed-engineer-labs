# Turn a Business Process into an AI Automation Opportunity: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Interview templates; simulated client sessions, Process-mapping tool as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Go from raw discovery notes to a scored, defensible AI automation opportunity for a real-world process.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `brief/` | Task and raw notes |
| `data/` | Samples (sample data) and parameters |
| `starter/` | Templates and a draft map |
| `final/` | Reference answer |
| `tools/` | Checks, baseline, BPMN generator, scoring |
| `test_*.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A Discovery Interview and Mapping the Nouns and Verbs", "Effort and Error Baselines and AS-IS Workflow Mapping"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the brief and raw notes.
2. Fill the analysis CSVs and run the discovery check.
3. Draw the AS-IS map.
4. Run the baseline.
5. List and score opportunities.
6. Write the canvas; compare with final/.

## Expected output
```
$ python tools/baseline.py data/params.json data/time_motion_priorauth.csv "" data/decision_time_priorauth.csv
# AS-IS baseline: Prior authorization intake (Cascade Mutual Health (sample))

Samples: time-and-motion 60 requests, turnaround 300 requests

Measure Value
Average handling time 11.00 min (median 10.90, p90 13.7)
Step: read request 2.54 min
Step: eligibility check 1.48 min
Step: pa list check 1.92 min
Step: key request 3.51 min
Step: route to reviewer 0.49 min
Step: query to provider 1.06 min
Turnaround (hours) median 38.0, p90 65.9; within target (at most 24 hours): 12.0%
Incomplete at first submission 35.0%
Intake effort per month 1191.7 hours = $47,667
Total people cost per month $47,667
Cost per request $7.33
$ python tools/opportunity_score.py final/opportunities.csv
1. O2 4.80  do first Automatic eligibility, PA-list and gold-card checks [Deterministic rules]
2. O1 4.40  do first Extract PA form, codes and notes into UM module fields [AI extraction + review]
3. O3 4.00  do first Ask providers for missing items at once with standard templates [Rules + templates]
4. O4 3.40  next     One-paragraph clinical summary with page references for reviewers [AI summarization]
5. O6 3.35  next     Gold-card check against a maintained provider table [Rules (after the Excel list becomes a table)]
6. O8 3.20  next     RPA bot to key requests in the green screen [RPA]
7. O7 2.45  later    New provider portal for uploads [New channel]
8. O5 3.05  not now  Approve or deny PA requests automatically [AI decision]
$ python tools/check_bpmn.py --xsd xsd final/process/as_is_priorauth.bpmn
OK   final/process/as_is_priorauth.bpmn: 12 nodes, 13 flows, 4 lanes (XSD valid)
$ pytest -q
4 passed
```

## Troubleshooting
- baseline.py: the empty QA argument -> Pass "" when you have no QA sample, as in the command shown

## Try it yourself
- Add the reviewer-side waiting time as a step and see how the recommendation changes.

## What this lab covers
Go from raw discovery notes to a scored, defensible AI automation opportunity for a real-world process.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Discovery check on your work
2. AS-IS map
3. Baseline and scoring
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
