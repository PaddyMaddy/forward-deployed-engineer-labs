# Building a ReAct Agent Loop with Planning: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python, provider SDKs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
See exactly what an agent framework does for you by writing the loop yourself: plan, tool calls, observations, stopping rules and provider adapters.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `agent_loop.py` | The ReAct loop: plan, then think / act / observe until an answer or the step limit |
| `models.py` | Model interface: offline ReAct stand-in, OpenAI Responses API adapter, Anthropic Messages API adapter |
| `requirements.txt` | Packages (minimum versions) |
| `test_agent_loop.py` | Tests: finishing the job, overdue, unknown incident, step limit, safe calculator, adapter wire formats |
| `tools.py` | Tools with strict JSON schemas: get_incident, search_kb, sla_deadline, minutes_between, safe calculator |
| `data/` | Three sample incidents |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- LLM APIs
- Python basics

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read tools.py, models.py and agent_loop.py.
2. Run `python agent_loop.py` and follow each step.
3. Change the time in the goal so the incident is overdue and run again.
4. Run `pytest -q`.
5. Optional: run with a real provider.

## Expected output
```
GOAL: Incident INC0010002: by when must it be resolved under our SLA, and how much time is left? It is now 2026-11-30 14:30.
PLAN
  1. Look up the incident to get its priority and opened time
  2. Find the SLA rule for that priority in the knowledge base
  3. Compute the resolution deadline
  4. Compute the minutes left until the deadline
  5. Answer with the deadline and the time left

STEP 1: Thought: I need get_incident.
  Action: get_incident({"number": "INC0010002"})
  Observation: {"number": "INC0010002", "short_description": "VPN drops every 10 minutes for the Austin office", "priority": "2", "state": "New", "opened_at": "2026-11-30 09:1

STEP 2: Thought: I need search_kb.
  Action: search_kb({"query": "P2 resolve within"})
  Observation: [{"source": "incident-sla.md", "text": "P2 (high, a team cannot work): respond within 1 hour, resolve within 8 hours.", "score": 3}, {"source": "incident-sla.md

STEP 3: Thought: I need sla_deadline.
  Action: sla_deadline({"priority": "2", "opened_at": "2026-11-30 09:10"})
  Observation: {"priority": "2", "resolve_within_hours": 8, "due": "2026-11-30 17:10"}

STEP 4: Thought: I need minutes_between.
  Action: minutes_between({"start": "2026-11-30 14:30", "end": "2026-11-30 17:10"})
  Observation: 160

STEP 5: Final answer: INC0010002 is priority 2 (P2 (high, a team cannot work)), opened 2026-11-30 09:10, so it must be resolved by 2026-11-30 17:10. At 2026-11-30 14:30, 160 minutes (2 h 40 min) are left.

Done in 5 model turns, 4 tool calls.
```

## Troubleshooting
- The agent loops forever with a real model -> That is what MAX_STEPS is for; also check the tool returns useful errors the model can act on
- OpenAI 400 error about a missing call_id -> Every function_call needs a function_call_output with the same call_id in the next request

## Try it yourself
- Add a tool that posts a work note to the incident and make the agent call it last.
- Let the model revise its plan after each observation.

## What this lab covers
See exactly what an agent framework does for you by writing the loop yourself: plan, tool calls, observations, stopping rules and provider adapters.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. With a provider (optional)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Real provider runs need paid OpenAI and Anthropic keys

See `CHANGES.md` for what was corrected compared with the first version of these files.
