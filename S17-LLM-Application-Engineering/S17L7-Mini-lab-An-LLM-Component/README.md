# An LLM Component with Validated Output, Tools and Fallback: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Anthropic, Gemini APIs; LiteLLM-style abstraction, OpenAI, OpenAI/Anthropic/Gemini SDKs, Pydantic, Python, provider SDKs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Assemble a production-style LLM component that a client team can call: validated output, tools, retries, fallback, guardrails and a clear hand-off to people.

## What's inside
| Folder / file | What it is |
|---|---|
| `triage_component/` | Package |
| `offline/` | Scripted provider APIs (real wire formats) |
| `mock_servicenow.py` | Local mock of the ServiceNow Table API |
| `tests/` | Tests |
| `.env.example` | Keys and instance settings (placeholders only) |
| `.gitignore` | Keeps .env out of Git |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Structured Outputs, Streaming, Parsing Errors and Guardrails", "Tool Calling Across Providers with Retries, Fallback and Key Safety", "Conversation Memory, Debugging and First Output Evaluation"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: copy `.env.example` to `.env` for the live API.

## Steps (same order as the video)
1. Run the offline demo and follow the four tickets.
2. Open reports/demo_results.json.
3. Run the tests.
4. Optional: start the mock ServiceNow and the API with your keys and call /triage.

## Expected output
```
[normal] AUTO via openai  tools=['get_incident', 'search_knowledge'] repairs=0 failures=[] problems=[]
   queue=network priority=2 kb=['KB0010001'] reply='Thanks, we are on it. Try this first: Open the VPN client, remove the profile, sign in aga'
[openai outage] AUTO via anthropic  tools=['get_incident', 'search_knowledge'] repairs=0 failures=['openai: InternalServerError 503'] problems=[]
[invalid JSON once] AUTO via openai  tools=['get_incident', 'search_knowledge'] repairs=1 failures=[] problems=[]
[injection] HUMAN via openai  tools=['search_knowledge'] repairs=0 failures=[] problems=[]
```

## Troubleshooting
- Everything goes to HUMAN -> Read 'problems' in the result: they name the rule that fired
- All providers failed -> Check keys and the provider status pages; the component already handed the ticket to a person

## Try it yourself
- Add Gemini as the third provider in the chain.
- Add a cost field per result from the token usage.
- Write five evaluation tickets for the component (see the lecture "Conversation Memory, Debugging and First Output Evaluation") and score it.

## What this lab covers
Assemble a production-style LLM component that a client team can call: validated output, tools, retries, fallback, guardrails and a clear hand-off to people.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Offline demo and tests
3. Live API (needs keys and a ServiceNow instance or the mock)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Live API needs paid provider keys, which are never typed

See `CHANGES.md` for what was corrected compared with the first version of these files.
