# Mid-Sprint Evals, Telemetry, Feedback and Production-Reality Tests: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Engagement repo, eval harness as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Deliver under change: evals on every change, telemetry and support from day one, feedback turned into tests, and tests made from production reality.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `claimpilot-slice/` | The slice with evals/, feedback/, telemetry, production-reality tests and CI |
| `starter/claimpilot-slice/app/extract.py` | The extractor before the mid-sprint fix |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Integrating Customer Data, Identity and APIs into a Slice"
- The lecture "Delivering While Things Change: Evals, Checkpoints and Scope"

## Setup
1. Open a terminal in the `claimpilot-slice` folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run the evals on the old extractor, then on the fixed one.
2. Read and run the production-reality tests.
3. Read the telemetry module and the support draft.
4. Convert the feedback to regression cases.
5. Run `pytest -q tests`.

## Expected output
```
$ cd claimpilot-slice && python evals/run_slice_evals.py ../starter/claimpilot-slice/app/extract.py
rule-extractor@1.0.0: field accuracy 97.9%, route accuracy 100.0%
  miss: c04_ocr_noise.txt total_charges: expected 40250.00, got None
GATE FAIL
$ cd claimpilot-slice && python evals/run_slice_evals.py
rule-extractor@1.1.0: field accuracy 100.0%, route accuracy 100.0%
GATE PASS
$ cd claimpilot-slice && python evals/add_feedback_cases.py feedback/reviewer_feedback.csv evals/regression_cases.jsonl
3 regression cases written to evals/regression_cases.jsonl
$ cd claimpilot-slice && pytest -q tests
24 passed
```

## Troubleshooting
- GATE FAIL on the old extractor -> That is the point of the step: the eval catches the regression before users do

## Try it yourself
- Teach normalize_amount the European number format (52.400,00) and decide which reality test should then change.
- Add an alert rule for review_rate above 50% to the support draft.

## What this lab covers
Deliver under change: evals on every change, telemetry and support from day one, feedback turned into tests, and tests made from production reality.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Evals: old vs new extractor
2. Feedback to regression cases
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Same: pull request checks turning green need the insurer's GitHub organization
- Same: branch protection with required status checks in the insurer's repository
- A live security checkpoint meeting with the insurer's security team cannot be staged
- Same simulated meeting: the checkpoint table walk-through

See `CHANGES.md` for what was corrected compared with the first version of these files.
