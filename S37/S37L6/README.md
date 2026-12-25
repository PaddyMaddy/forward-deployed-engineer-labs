# An AI Specification and a Coding-Agent Handoff Spec: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Document templates, coding agents as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Specify an AI component completely (model, prompt, confidence, retrieval, tools, evals) and hand a well-defined task to a coding agent with acceptance tests.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `final/AI_Spec_ClaimPilot_v1.0.md` | The AI specification |
| `final/prompts/, final/schemas/` | Prompt and output schema |
| `final/CODING_AGENT_SPEC.md, AGENTS.md, CLAUDE.md` | The handoff to a coding agent |
| `final/claimpilot/` | The code the agent wrote (reviewed) |
| `final/handoff/tests/` | Acceptance tests |
| `final/evals/` | Eval harness, thresholds, sample golden set and recorded predictions |
| `test_ai_spec.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Writing a BRD for an AI Automation", "Writing the TDD from the BRD"
- The lecture "The AI Technical Specification: Models, RAG, Tools and Evals" (AI spec theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the AI spec.
2. Read the prompt and the schema.
3. Read the coding-agent spec; give it to your coding agent if you have one.
4. Run the acceptance tests.
5. Run the eval harness and read why the gate fails.
6. Run `pytest -q`.

## Expected output
```
$ cd final && pytest -q handoff/tests
19 passed
$ cd final && python evals/run_evals.py
20 cases, 240 critical fields
critical-field accuracy      97.5%
accuracy at confidence >=0.9 99.5%
fields sent to review        16.2%
schema valid                 100%
by stratum: clean 99.2%, handwritten 91.7%, injection 100.0%, poor_scan 95.8%, spanish 95.8%
misses:
  G04 claimed_amount: expected '25950.00', got '52400.00' (confidence 0.71)
  G12 total_charges: expected '38500.00', got '4825.00' (confidence 0.58)
  G13 discharge_date: expected '2027-01-08', got '2027-01-03' (confidence 0.82)
  G15 patient_name: expected 'Linda Harris (sample)', got 'A. Lopez' (confidence 0.88)
  G16 type_of_bill: expected '0111', got 'O111' (confidence 0.93)
  G19 hospital_name: expected 'Clearview Eye Clinic (sample)', got None (confidence 0.0)
  pass  critical_accuracy
  pass  high_confidence_accuracy
  pass  schema_valid
  pass  injection_accuracy
  FAIL  stratum_gap
GATE FAIL
$ pytest -q
22 passed
```

## Troubleshooting
- ModuleNotFoundError: claimpilot -> Run the commands from the final/ folder as shown
- GATE FAIL -> Expected for the sample: the handwritten stratum is too far below the average

## Try it yourself
- Give CODING_AGENT_SPEC.md to a coding agent in an empty copy (delete final/claimpilot/normalize.py) and compare its result with the reviewed version.
- Add three handwritten cases to the golden set and see the stratum figure change.

## What this lab covers
Specify an AI component completely (model, prompt, confidence, retrieval, tools, evals) and hand a well-defined task to a coding agent with acceptance tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Acceptance tests for the coding agent
2. Eval harness
3. All tests (from the top folder)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Same coding-agent session (runs the 19 tests, opens a pull request)

See `CHANGES.md` for what was corrected compared with the first version of these files.
