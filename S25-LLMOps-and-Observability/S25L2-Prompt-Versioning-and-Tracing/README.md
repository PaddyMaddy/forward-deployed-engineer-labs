# Prompt Versioning and Tracing with Langfuse, MLflow, LangSmith: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Langfuse, MLflow, LangSmith as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Version prompts and trace an LLM app with MLflow, Langfuse and LangSmith, and see how a prompt label or alias moves production traffic.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/, kb/` | Helpdesk pipeline with a stand-in model, and its knowledge base |
| `prompts/` | Prompt versions |
| `mlflow_tracking.py, langfuse_tracing.py, langsmith_tracing.py` | One script per platform |
| `tests/` | Tests |
| `requirements.txt, .env.example` | Packages and keys |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Evaluating AI Systems: Golden Datasets, Rubrics and Human Review" (why LLM apps need observability)
- Free accounts on Langfuse Cloud and LangSmith for those two parts (or a self-hosted Langfuse)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For Langfuse and LangSmith: create the accounts, copy `.env.example` to `.env` and fill in the keys.

## Steps (same order as the video)
1. Run the MLflow script and open the MLflow UI.
2. Run the Langfuse script and open Traces and Prompts.
3. Run the LangSmith script and open the project and Prompts.
4. Compare: where do prompt versions, token usage and user ids show up in each?

## Expected output
```
registered prompts:/helpdesk-answer/1  (first version)
registered prompts:/helpdesk-answer/2  (security rules; keep every step)

prompt status    ms   in  out  spans
v1     OK       111  166   70  helpdesk.answer > retrieve > chat
v1     OK        30  138   48  helpdesk.answer > retrieve > chat
v1     OK        30   98   53  helpdesk.answer > retrieve > chat
v2     OK        50  205   70  helpdesk.answer > retrieve > chat
v2     OK        44  177   48  helpdesk.answer > retrieve > chat
v2     OK        42  136   53  helpdesk.answer > retrieve > chat
(milliseconds differ from run to run)
```

## Troubleshooting
- mlflow ui: command not found -> Install the full `mlflow` package (mlflow-skinny has no UI)
- Nothing appears in Langfuse -> Short scripts must call langfuse.flush(); check LANGFUSE_BASE_URL matches your region
- LangSmith shows no runs -> Set LANGSMITH_TRACING=true and LANGSMITH_API_KEY in the environment

## Try it yourself
- Add a v3 prompt and promote it with the alias / label only.
- Add a user feedback score to a Langfuse trace with create_score.
- Send the same traces to Langfuse through OpenTelemetry (set-up of the lecture "Structured Logs and OpenTelemetry GenAI Traces into Grafana", Langfuse OTLP endpoint).

## What this lab covers
Version prompts and trace an LLM app with MLflow, Langfuse and LangSmith, and see how a prompt label or alias moves production traffic.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. MLflow (local)
3. Langfuse and LangSmith (accounts)
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, Langfuse needs a signed-in account and API keys
- SIM, LangSmith needs a signed-in account and API key

See `CHANGES.md` for what was corrected compared with the first version of these files.
