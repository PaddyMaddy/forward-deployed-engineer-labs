# Dependency Injection, Middleware and Serving LLM Chains as APIs: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match FastAPI, Pydantic, Swagger UI as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Keep a FastAPI service testable and observable, and put an LLM chain behind clean endpoints.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Package |
| `pyproject.toml` | Project, dependencies, pytest settings |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A CRUD API with FastAPI: Methods, Status Codes, Versions, OpenAPI"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read config, dependencies and middleware.
2. Read the chain.
3. Run the API and call the summary endpoints (normal and streaming).
4. Optionally switch to a real model.
5. Run the tests.

## Expected output
```
HTTP/1.1 200 OK
x-request-id: demo-001
x-process-time-ms: 25.3
{"summary":"VPN drops every 10 minutes. Austin office, since the client update. Category: network. Priority: P2.","request_id":"demo-001"}

event: token
data: {"token": "Laptop"}

event: token
data: {"token": " battery"}
...
INFO ticket_api: POST /v1/summarize -> 200 in 25.3 ms [demo-001]
```

## Troubleshooting
- Streaming arrives all at once -> Use curl -N; behind nginx keep X-Accel-Buffering: no (FastAPI sets it for SSE)
- ModuleNotFoundError: langchain_anthropic -> Install the provider package only when you use that provider

## Try it yourself
- Add a setting `MAX_BATCH`, read from the environment with a default of 20, and use it in the batch endpoint instead of the fixed number. Then write a test that overrides `get_settings` to return a limit of 2 and checks that a batch of 3 gets status 413.
- Add a dependency that limits concurrent model calls (Depends(max_concurrency=...) in FastAPI 0.163+).
- Log the request id inside the chain with a LangChain callback.

## What this lab covers
Keep a FastAPI service testable and observable, and put an LLM chain behind clean endpoints.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Call it
3. Real model (optional)
4. Test

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- The run with a real model needs a paid Anthropic API key that the demo does not have

See `CHANGES.md` for what was corrected compared with the first version of these files.
