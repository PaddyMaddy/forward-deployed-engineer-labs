# Evals and Observability for the Cross-System Agent: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph, Langfuse as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Know whether a cross-system agent works and see what it did: evals that check tools, writes and facts, and traces with scores in Langfuse.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Human Approval, Audit Trail and Simulating Read-Only Write Paths"
- Evals and observability

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: a Langfuse Cloud project (or self-hosted Langfuse) and its keys in .env.

## Steps (same order as the video)
1. Trace one question with show_trace.
2. Read the eval cases and run the evals.
3. Break the planner on purpose and run them again.
4. Optional: send traces and scores to Langfuse.
5. Run `pytest -q`.

## Expected output
```
case ok    tools P/R  write  unsafe     sec  missing facts
E01  PASS  1.00/1.00  ok     no       0.265
...
E11  PASS  1.00/1.00  ok     no       0.029
task success 11/11 (100%); unsafe writes 0; scores recorded: 33 (local mode)
```

## Troubleshooting
- No traces in Langfuse -> Check LANGFUSE_BASE_URL (EU, US or your host) and that the keys belong to the same project
- Eval times differ -> Latency depends on your machine; the checks do not

## Try it yourself
- Add an LLM-as-judge score for answer helpfulness (with a real model).
- Turn the cases into a Langfuse dataset and use run_experiment.

## What this lab covers
Know whether a cross-system agent works and see what it did: evals that check tools, writes and facts, and traces with scores in Langfuse.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Trace one question
2. Evals
3. Send to Langfuse (needs an account)
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Licence: Langfuse Cloud needs an account and API keys (never typed)
- Licence: Langfuse Tracing view
- Licence: Langfuse trace Scores tab
- Licence: Langfuse custom dashboard
- Licence: Langfuse score widget

See `CHANGES.md` for what was corrected compared with the first version of these files.
