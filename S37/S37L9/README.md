# From Business Requirement to BRD, TDD and AI Specification: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Write the full document set for a new AI feature from one business email: BRD, TDD and AI specification.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `brief/` | The requirement email |
| `starter/` | Templates |
| `final/` | Reference documents |
| `tools/` | Checks |
| `test_minilab.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Writing a BRD for an AI Automation", "Writing the TDD from the BRD", "An AI Specification and a Coding-Agent Handoff Spec"
- The lectures "Turn a Business Process into an AI Automation Opportunity" and "Scope and Cost an AI Automation with a Pilot Plan" (prior auth discovery and scope)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the email.
2. Write the BRD and lint it.
3. Write the TDD and the trace matrix; check them.
4. Write the AI spec; check it.
5. Compare with final/.

## Expected output
```
$ python tools/brd_lint.py final/BRD_PriorAuth_v1.0.md
FR 9 DR 3 IR 3 AC 9: OK
$ python tools/trace_check.py final/BRD_PriorAuth_v1.0.md final/TDD_PriorAuth_v1.0.md final/trace_matrix.csv
9 FRs traced: OK
$ python tools/ai_spec_check.py final/AI_Spec_PriorAuth_v1.0.md
AI SPEC OK
$ python tools/brd_lint.py starter/BRD_template.md
FR 1 DR 0 IR 0 AC 0: 4 problem(s)
  - FR-01: no 'shall' (not a testable requirement)
  - FR-01: vague word 'user-friendly'
  - FR-01: priority '' is not Must / Should / Could / Won't
  - FR-01: no acceptance criterion
$ python tools/ai_spec_check.py starter/AI_Spec_template.md
2 gap(s):
  - model table has 0 candidate(s) (need at least 2)
  - evaluation strategy has 0 numeric threshold(s) (need at least 3)
$ pytest -q
2 passed
```

## Troubleshooting
- trace_check: section does not exist -> Copy the TDD heading exactly, including its number, into the trace matrix

## Try it yourself
- Add concurrent review (inpatient continued-stay requests) as a second scope and extend all three documents.

## What this lab covers
Write the full document set for a new AI feature from one business email: BRD, TDD and AI specification.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Check the reference answer
2. Check your work
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
