# A LangGraph Agent That Answers and Acts Across Systems: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Combine several enterprise systems in one agent: the agent only talks MCP, numbers come from tools, and writes depend on the service account.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lecture "MCP Servers for ServiceNow and SAP with Least-Privilege Accounts"
- LangGraph

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read hub.py, planner.py and graph.py.
2. Ask the order question with and without ALLOW_WRITES.
3. Ask the warranty and orders questions.
4. Run `pytest -q`.

## Expected output
```
  tool get_sales_order(order=5001)
  tool search_incidents(text=5001, open_only=True)
  tool get_business_partner(partner=1000123)
  WRITE create_incident -> done
SAP order 5001 (18450.00 USD, requested delivery 2026-11-24) is not yet processed for delivery, delivery block 01 (credit limit block (sample configuration)); open incidents: none; customer 1000123 is Acme Retail (sample); done: create_incident -> INC0010106.
```

## Troubleshooting
- AGENT_MCP=stdio hangs -> Start the three mocks first (ports 9971-9973) or unset AGENT_MCP
- Different incident number -> The mock keeps a counter; numbers depend on how many incidents you created

## Try it yourself
- Add a question type: 'which orders of Acme Retail are blocked?'
- Replace FakePlanner with a real model and run the same tests.

## What this lab covers
Combine several enterprise systems in one agent: the agent only talks MCP, numbers come from tools, and writes depend on the service account.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Ask
2. Watch the graph, then hit the rate limit
3. Over stdio
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Model configuration with a hosted chat model: the project has no such configuration (the planner is the deterministic FakePlanner, demo_spec: 'a hosted chat model needs...
- The same simulated model-configuration screen: tool catalog, output schema, output check for a hosted model

See `CHANGES.md` for what was corrected compared with the first version of these files.
