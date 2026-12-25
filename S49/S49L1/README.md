# A Supervisor Agent Team with ServiceNow via MCP and Runbook RAG: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph, MCP SDK, A2A SDK, Google ADK or Microsoft Agent Framework, ServiceNow PDI as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build a supervisor-and-workers agent team with LangGraph and give it enterprise tools through an MCP server instead of direct API calls.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | Runbooks and the mock ServiceNow. Work here. |
| `final/agents/` | RAG, model, graph |
| `final/mcp_servers/` | The ServiceNow MCP server |
| `final/servicenow/` | Mock ServiceNow Table API |
| `final/tests/` | 4 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Agents, LangGraph, MCP
- Optional: a ServiceNow PDI (developer.servicenow.com) instead of the mock

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the runbooks.
2. Build the MCP server and try it in the MCP Inspector.
3. Build the RAG and the model.
4. Build the graph.
5. Run the three incidents.
6. Run the tests.

## Expected output
```
supervisor -> triage
triage: 'VPN drops every 10 minutes for the Austin office' -> network, Network Ops, P2
supervisor -> runbook
runbook: RB-NET-001 'VPN drops every few minutes' (bm25 4.12) -> fix needs a change request
supervisor -> servicenow
servicenow: INC0010002 -> In Progress, Network Ops; work note added
supervisor -> FINISH
```

## Troubleshooting
- ModuleNotFoundError: mcp.server.fastmcp -> MCP SDK v2 renamed FastMCP to MCPServer (from mcp.server.mcpserver import MCPServer)
- KeyError on a tool result -> Tools returning a plain dict arrive as JSON text; parse r.content[0].text (graph.mcp_call does)
- 401 from the mock -> SN_USER / SN_PASSWORD must match the mock (paddy.admin / change-me-locally)

## Try it yourself
- Add a 'kb' worker that calls search_kb when no runbook matches.
- Swap RuleBasedModel for OpenAIModel and compare routes.

## What this lab covers
Build a supervisor-and-workers agent team with LangGraph and give it enterprise tools through an MCP server instead of direct API calls.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run as separate services (one terminal each)
3. Run the team against the in-process mock
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- ServiceNow PDI not guaranteed (licence / access)

See `CHANGES.md` for what was corrected compared with the first version of these files.
