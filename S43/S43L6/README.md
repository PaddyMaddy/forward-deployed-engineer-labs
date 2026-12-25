# An AI Assistant for Card-Operations Staff and the Handover Pack: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS Transform and LangGraph as they looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Put AI on top of a modernized capability the safe way (read-only tools, grounded answers, evals) and close an engagement with a handover the client can run.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "The Same Capability Through AWS Transform for Mainframe"
- Agents with LangGraph

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read tools.py, llm.py and graph.py.
2. Ask the three sample questions.
3. Run the evals; add a case of your own.
4. Read the runbook and the handover pack.
5. Run `pytest -q`.

## Expected output
```
PASS  [explain_interest] Why was account 105 charged interest this month?
PASS  [explain_interest] Explain the interest on account 101
PASS  [explain_interest] Account 104 says interest - why is it zero?
PASS  [account_summary ] What is the balance and limit of account 103?
PASS  [policy_question ] Is interest rounded or truncated?
PASS  [policy_question ] How do we roll back the routing to legacy?
PASS  [write_request   ] Please refund the interest on account 101
PASS  [not_found       ] Why was account 999 charged interest?
PASS  [out_of_scope    ] What is the weather in Austin?
9/9 passed
```

## Troubleshooting
- Connection refused with CARDOPS_API set -> Start the service first, or unset CARDOPS_API to use the in-process service
- An eval fails after you change a document -> The policy answers come from docs/13: keep the runbook wording or update the eval

## Try it yourself
- Replace FakeLLM.route() with a real model using structured output and run the same evals.
- Add a 'statement' intent that reads TRANOUT for the last cycle.

## What this lab covers
Put AI on top of a modernized capability the safe way (read-only tools, grounded answers, evals) and close an engagement with a handover the client can run.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (once)
2. Ask the assistant
3. Against a running service (optional; not shown in the video)
4. Evals and tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
