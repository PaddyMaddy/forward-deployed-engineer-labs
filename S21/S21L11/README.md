# A Multi-Agent Enterprise Assistant for Finance and Inventory: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match A2A SDK, CrewAI, Google ADK, LangGraph, LangSmith, MCP Inspector, MCP Python SDK, Microsoft Agent Framework as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Combine everything from this section: a supervisor, agents behind A2A and MCP, a human approval and tracing, in one assistant.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `assistant.py` | LangGraph supervisor: inventory agent (A2A), finance agent (MCP), approval interrupt, purchase order |
| `connectors.py` | MCP tools and an A2A agent as LangChain tools |
| `fake_llm.py` | Offline stand-in chat model (RuleChatModel) and get_chat_model() to switch to a real one |
| `finance_mcp_server.py` | Finance MCP server: budget, quote, purchase order with approval rule |
| `inventory_agent.py` | The A2A warehouse agent from the lecture "A2A Agent Cards and Tasks Across Frameworks" |
| `requirements.txt` | Packages (minimum versions) |
| `run_assistant.py` | Runs a request; approves or denies |
| `test_assistant.py` | Tests: purchase path, denial, in-stock path, server-side approval rule |
| `data/` | Sample budget and catalog |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A LangGraph Workflow with Routing and Persistent Checkpoints", "Supervisor and Specialist Agents in LangGraph and CrewAI", "Building and Securing an MCP Server with Approvals", "A2A Agent Cards and Tasks Across Frameworks", "Tracing, Debugging and Cost-Tuning Agents with LangSmith"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run the purchase request and approve it.
2. Run it again and deny it.
3. Run an in-stock request.
4. Optional: inspect the finance server and trace the run.
5. Run `pytest -q`.

## Expected output
```
APPROVAL NEEDED: create_purchase_order 4 x LAP-DEV-16 = USD 12,800 (IT budget left USD 62,000) -> approved by Maddy
  supervisor: need 4 x LAP-DEV-16
  inventory_agent -> A2A warehouse: 0 available (TASK_STATE_COMPLETED)
  finance_agent -> MCP budget_left: USD 62,000; quote: 4 x USD 3,200 = USD 12,800 (approval needed)
  approval: approved by Maddy
  finance_agent -> MCP create_purchase_order: PO-2026-0001
ANSWER: 0 LAP-DEV-16 in stock, so I raised PO-2026-0001 for 4 units (USD 12,800, approved by Maddy, vendor Summit Parts (sample)).
$ python run_assistant.py --deny
APPROVAL NEEDED: create_purchase_order 4 x LAP-DEV-16 = USD 12,800 (IT budget left USD 62,000) -> denied by Maddy
  supervisor: need 4 x LAP-DEV-16
  inventory_agent -> A2A warehouse: 0 available (TASK_STATE_COMPLETED)
  finance_agent -> MCP budget_left: USD 62,000; quote: 4 x USD 3,200 = USD 12,800 (approval needed)
  approval: denied
ANSWER: Purchase not approved by Maddy.
$ python run_assistant.py "We need 3 standard laptops for interns (REQ-8121)."
  supervisor: need 3 x LAP-STD-14
  inventory_agent -> A2A warehouse: 9 available (TASK_STATE_COMPLETED)
  supervisor: enough stock
ANSWER: 3 x LAP-STD-14 are in stock; ask the warehouse to reserve them.
```

## Troubleshooting
- The purchase order is refused by the server -> Good: the server enforces the approval rule itself; the graph must pass approved_by
- Resume runs the whole request again -> Resume with Command(resume=...) and the same thread_id

## Try it yourself
- Let the assistant split the order between in-stock and purchased units.
- Add a CrewAI or ADK agent behind A2A as a third specialist.

## What this lab covers
Combine everything from this section: a supervisor, agents behind A2A and MCP, a human approval and tracing, in one assistant.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Inspect and trace (optional)
3. Test

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
