# API, Database and File Tools with Structured JSON Outputs: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenAI Agents SDK, Claude Agent SDK as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Write tools an enterprise can trust: typed inputs and outputs, checks before and after every call, read-only data access, a file sandbox, and a structured final answer.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `claude_agent_app.py` | Claude Agent SDK: @tool + create_sdk_mcp_server, allowlist, permission callback, output_format JSON schema; --local check over MCP |
| `enterprise_tools.py` | API, database and file tools with Pydantic inputs/outputs, preconditions and postconditions; TriageReport schema |
| `mock_servicenow.py` | Local mock ServiceNow Table API (stands in for a PDI) |
| `openai_agents_app.py` | OpenAI Agents SDK: function tools, failure messages, Agent with output_type=TriageReport, a run |
| `requirements.txt` | Packages (minimum versions) |
| `scripted_model.py` | Offline Model for the Agents SDK (plays the triage steps, builds the report from tool results) |
| `seed_incident.py` | Adds the demo incident INC0010201 |
| `setup_db.py` | Creates the read-only demo database data/orders.db |
| `test_tools_and_agents.py` | Tests: preconditions, read-only DB, typed results, Agents SDK run, error messages, Claude tools over MCP |
| `data/` | Sample orders (customers labeled sample) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Building a ReAct Agent Loop with Planning"
- The lecture "Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes" (mock ServiceNow)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python setup_db.py` once to create the sample database.

## Steps (same order as the video)
1. Read enterprise_tools.py.
2. Run the OpenAI Agents SDK version offline.
3. Run the Claude Agent SDK tools over MCP with --local.
4. Optional: run both with real keys.
5. Run `pytest -q`.

## Expected output
```
tool call  : get_incident {"number": "INC0010201"}
tool result: {"number":"INC0010201","short_description":"Orders stuck in 'pending' for Acme Retail (sample) since 06:00","p
tool call  : query_orders {"customer": "Acme Retail (sample)", "status": "pending"}
tool result: {"customer":"Acme Retail (sample)","status":"pending","count":2,"total_usd":23850,"orders":[{"order_id":"SO-10
tool call  : read_contract {"name": "acme-retail-sample-contract.md"}
tool result: {"name":"acme-retail-sample-contract.md","text":"# Service agreement: Acme Retail (sample) and PaddyMaddy\n\nS

final_output is a TriageReport
{
  "incident": "INC0010201",
  "priority": "2",
  "customer": "Acme Retail (sample)",
  "pending_orders": 2,
  "value_at_risk_usd": 23850,
  "resolve_within_hours": 6,
  "credit_per_late_hour_pct": 2.0,
  "recommendation": "Resolve within 6 h of opening; send status updates every 2 h; each late hour costs 2% of USD 23,850.",
  "sources": [
    "ServiceNow INC0010201",
    "orders.db (2 pending orders)",
    "contracts/acme-retail-sample-contract.md"
  ]
}

--- python claude_agent_app.py --local ---
mcp__paddymaddy__get_incident  input_schema={"type": "object", "properties": {"number": {"type": "string", "description": "Incident number, e.g. INC0010201"}}, "required": ["number"]}  readOnly=True
mcp__paddymaddy__query_orders  input_schema={"type": "object", "properties": {"customer": {"type": "string"}, "status": {"type": "string", "enum": ["pending", "shipped", "delivered", "any"]}}, "required": ["customer"]}  readOnly=True
mcp__paddymaddy__read_contract  input_schema={"type": "object", "properties": {"name": {"type": "string", "description": "File name, e.g. acme-retail-sample-contract.md"}}, "required": ["name"]}  readOnly=True
call get_incident{"number": "INC0010201"} -> is_error=False {"number":"INC0010201","short_description":"Orders stuck in 'pending' for Acme Retail (sam
call query_orders{"customer": "Acme Retail (sample)", "status": "pending"} -> is_error=False {"customer":"Acme Retail (sample)","status":"pending","count":2,"total_usd":23850,"orders"
call read_contract{"name": "../internal-note.txt"} -> is_error=True Tool error: access outside the contracts folder is not allowed
output_format schema fields: incident, priority, customer, pending_orders, value_at_risk_usd, resolve_within_hours, credit_per_late_hour_pct, recommendation, sources
```

## Troubleshooting
- The model sees only 'An error occurred while running the tool.' -> That is the Agents SDK default; pass failure_error_function (as here) so precondition messages reach the model
- `CLINotFoundError` from the Claude Agent SDK -> Install the package from PyPI (it bundles the Claude Code CLI) or set cli_path
- Structured output fails validation -> Make every field come from a tool; keep the schema small and flat

## Try it yourself
- Add a refund_estimate tool and a field for it in TriageReport.
- Make query_orders paginate with an offset parameter.

## What this lab covers
Write tools an enterprise can trust: typed inputs and outputs, checks before and after every call, read-only data access, a file sandbox, and a structured final answer.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. OpenAI Agents SDK
3. Claude Agent SDK
4. Test

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- OpenAI live run needs a paid key

See `CHANGES.md` for what was corrected compared with the first version of these files.
