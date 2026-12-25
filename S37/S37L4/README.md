# Writing the TDD from the BRD: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Write a technical design that developers can build from and testers can check, with business rules as executable, versioned code.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `input/` | The BRD |
| `final/` | TDD, rules, rule cases and the trace matrix |
| `tools/` | trace_check.py |
| `test_*.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Writing a BRD for an AI Automation" (BRD)
- HLD, LLD
- The lecture "Writing a TDD: Architecture, Rules, Integrations and Auth" (TDD theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the BRD.
2. Read the TDD sections 1-3.
3. Run the rule tests; change a rule and see a case fail.
4. Read sections 4-7.
5. Run the trace check.
6. Run `pytest -q`.

## Expected output
```
$ pytest -q test_rules.py
11 passed
$ python tools/trace_check.py input/BRD_ClaimPilot_v1.0.md final/TDD_ClaimPilot_v1.0.md final/trace_matrix.csv final/rules/rule_cases.json
16 FRs traced: OK
$ pytest -q
13 passed
```

## Troubleshooting
- A rule case fails after you change a threshold -> That is the point: update the rule version and the expected result together, with the business owner's OK

## Try it yourself
- Your task from the video: add BR-15 (a claim whose admission date is in the future goes to review with the reason `rule_failed`) to the YAML file and the engine, add a routing case, and update the test that expects fourteen results.
- Add a rule case for an emergency admission without an assignment of benefits form.

## What this lab covers
Write a technical design that developers can build from and testers can check, with business rules as executable, versioned code.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Rules
2. Traceability
3. All tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
