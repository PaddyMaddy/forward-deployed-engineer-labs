# Supervisor and Specialist Agents in LangGraph and CrewAI: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph, CrewAI as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build a supervisor-and-specialists team, see how handoffs work and what they cost, and know when one agent is enough.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `crew.py` | The same team in CrewAI (Process.hierarchical with a manager LLM); runs in its own venv |
| `fake_llm.py` | Offline stand-in chat model (RuleChatModel) and get_chat_model() to switch to a real one |
| `requirements.txt` | Packages (minimum versions) |
| `single_agent.py` | The same request with one agent and all tools |
| `specialists.py` | IT, HR and finance specialist agents (create_agent), each with only its own tools |
| `supervisor.py` | LangGraph supervisor with Command(goto=...) handoffs and an LLM-call counter |
| `test_team.py` | Tests: handoffs carry context, least privilege, call counts |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Multi-Agent Systems: Patterns, Handoffs and When Not to Use Them"
- The lecture "A Task-Automation Agent That Picks Tools and Finishes a Job"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. CrewAI goes in its own virtual environment (see COMMANDS.md): crewai 1.15 pins versions that clash with MCP 2.x.

## Steps (same order as the video)
1. Run the supervisor and read the handoffs.
2. Run the single agent and compare the LLM calls.
3. Optional: run the CrewAI crew.
4. Run `pytest -q`.

## Expected output
```
REQUEST: Paddy is moving to the Denver office next week: update the shipping address for his laptop, and how many leave days can he carry over?
  it_agent      task: Paddy is moving to the Denver office next week:
                result: Done: shipping address of paddy: Austin office -> Denver office.
  hr_agent      task: how many leave days can he carry over? (this is about Paddy; the request was: Paddy is moving to the Denver office next week: update the shipping address for his laptop, and how many leave days can he carry over?)
                result: Paddy has 13 unused days; up to 10 carry over, so 10 days move to next year.
ANSWER: Done: shipping address of paddy: Austin office -> Denver office. Paddy has 13 unused days; up to 10 carry over, so 10 days move to next year.
LLM calls: 7

$ python single_agent.py
ANSWER: Done: shipping address of paddy: Austin office -> Denver office. Paddy has 13 unused days; up to 10 carry over, so 10 days move to next year.
LLM calls: 2
```

## Troubleshooting
- A specialist fails with missing information -> Handoffs must carry context (who, what, ids); the supervisor adds it here
- pip cannot install crewai next to mcp 2.x -> Expected: crewai 1.15 pins mcp<2; use a separate venv

## Try it yourself
- Add a facilities specialist and a request that needs three specialists.
- Give the supervisor a budget of 5 LLM calls and stop when it is used up.

## What this lab covers
Build a supervisor-and-specialists team, see how handoffs work and what they cost, and know when one agent is enough.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. CrewAI (separate venv, key needed)
3. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
