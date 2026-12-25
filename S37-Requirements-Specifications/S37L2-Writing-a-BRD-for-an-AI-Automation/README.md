# Writing a BRD for an AI Automation: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Write a business requirements document whose every requirement is testable and traced to an acceptance criterion.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `starter/` | BRD template |
| `final/` | The approved BRD and the requirements export |
| `tools/` | Linter and exporter |
| `test_brd.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Discovery and scoping outputs (baseline, TO-BE, scope)
- The lecture "Writing a BRD: Problem, Scope, Requirements and Acceptance" (BRD theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Lint the template and read the problems.
2. Write sections 1-7.
3. Write FRs, DRs and IRs with 'shall'.
4. Write the acceptance criteria.
5. Lint and export.
6. Run `pytest -q`.

## Expected output
```
$ python tools/brd_lint.py starter/BRD_template.md
FR 1 DR 0 IR 0 AC 0: 4 problem(s)
  - FR-01: no 'shall' (not a testable requirement)
  - FR-01: vague word 'user-friendly'
  - FR-01: priority '' is not Must / Should / Could / Won't
  - FR-01: no acceptance criterion
$ python tools/brd_lint.py final/BRD_ClaimPilot_v1.0.md
FR 16 DR 8 IR 5 AC 15: OK
$ python tools/export_requirements.py final/BRD_ClaimPilot_v1.0.md final/requirements.csv
wrote 29 requirements to final/requirements.csv
$ pytest -q
4 passed
```

## Troubleshooting
- vague word 'fast' -> Replace it with a number and a measure, for example 'within 5 minutes of arrival'
- no acceptance criterion -> Add an AC row whose Covers column names the FR

## Try it yourself
- Your task from the video: add FR-17 (reviewers need to see the original email that came with a claim) as a "shall" statement with a priority and a source. Add an acceptance criterion, run the linter, export again and confirm 30 requirements.
- Add FR-18 for Spanish documents and its acceptance criterion; lint again.
- Import final/requirements.csv into a Jira test space.

## What this lab covers
Write a business requirements document whose every requirement is testable and traced to an acceptance criterion.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Lint the template and the BRD
2. Export requirements
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
