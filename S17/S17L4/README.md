# Tool Calling Across Providers with Retries, Fallback and Key Safety: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenAI, Anthropic, Gemini APIs; LiteLLM-style abstraction as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build tool calling that works across providers and keeps working when a provider fails, without ever exposing a key.

## What's inside
| Folder / file | What it is |
|---|---|
| `tools.py` | Tools defined once, validated, against ServiceNow |
| `adapters.py` | OpenAI, Anthropic and Gemini tool formats |
| `loop.py` | The tool loop |
| `resilience.py` | Retries with backoff + jitter, provider fallback |
| `keys.py` | Key loading, masking, log redaction |
| `live_run.py` | The same loop with the real OpenAI API (needs a key) |
| `litellm_router.py` | The same fallback with LiteLLM |
| `demo.py` | Offline end-to-end run |
| `offline/` | Scripted provider APIs (real wire formats) |
| `mock_servicenow.py` | Local mock of the ServiceNow Table API |
| `tests/` | Tests |
| `.env.example` | Keys and instance settings (placeholders only) |
| `.gitignore` | Keeps .env out of Git |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Structured Outputs, Streaming, Parsing Errors and Guardrails"
- Optional: keys for OpenAI, Anthropic, Gemini and a ServiceNow Personal Developer Instance

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: copy `.env.example` to `.env` and fill your keys and ServiceNow instance (without an instance, use the local mock).

## Steps (same order as the video)
1. Run `python demo.py` and read the log lines: retry, tool calls, fallback, redaction.
2. Run `python litellm_router.py`.
3. Start the mock ServiceNow and call a tool over HTTP.
4. Run the tests.
5. With keys: run `python live_run.py INC0010002` (OpenAI and your ServiceNow instance, or the local mock).

## Expected output
```
WARNING resilience: attempt 1 failed (InternalServerError 503), retrying in 0.37s   (the wait is random)
[openai] 2 model calls, tools: ['get_incident', 'search_knowledge']
   INC0010002 (VPN drops every 10 minutes for the Austin office) is priority 2, state 1, with PaddyMaddy Service Desk. Knowledge article KB0010001 'How to reset your VPN profile' should help: ...
[anthropic] 2 model calls ...
[gemini] 2 model calls ...
fallback: answered by anthropic after ['openai: InternalServerError 503']
INFO    keys: calling the API with key [REDACTED]
masked for display: sk-p...d4
```

## Troubleshooting
- Two layers of retries (slow failures) -> Set max_retries=0 on the SDK clients when you use resilience.retry
- 400 invalid tool schema -> Strict tools need additionalProperties false and required fields
- The model loops calling tools -> Keep max_steps small and return clear tool errors; hand over to a person at the limit
- 401 from ServiceNow -> Check SN_USER / SN_PASSWORD; never retry 401

## Try it yourself
- Add a tool create_incident with a confirmation step before it runs.
- Make the fallback order cheapest-first and log the cost per answer.
- Add a circuit breaker that skips a provider for 60 s after 3 failures.

## What this lab covers
Build tool calling that works across providers and keeps working when a provider fails, without ever exposing a key.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Offline
3. Tools over HTTP against the local mock
4. Live run (needs an OpenAI key; fill .env first)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Live run needs a paid OpenAI key and a ServiceNow password, which are never typed

See `CHANGES.md` for what was corrected compared with the first version of these files.
