# An MCP Server in Front of an Enterprise System: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match the MCP Python SDK and AI hosts such as Claude Desktop and VS Code as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build an MCP server that lets an AI assistant work with ServiceNow and SAP safely: few tools, validated inputs, confirmation before writes, an audit trail.

## What's inside
| Folder / file | What it is |
|---|---|
| `enterprise_mcp.py` | The MCP server |
| `mcp_client_demo.py` | An MCP client that calls every tool |
| `mocks/` | Local ServiceNow, SAP and Salesforce stand-ins |
| `clients/` | API clients used by the tools |
| `.mcp.json` | VS Code config (on macOS and Linux, change the command to `.venv/bin/python`) |
| `config/` | Claude Desktop config example |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "SAP, Salesforce and ServiceNow APIs: Catalogs, OData, Webhooks"
- MCP basics (tools, resources, prompts)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Start the mocks.
2. Start the MCP server with `--http`.
3. Run the demo client and read the audit lines.
4. Optional: connect VS Code or Claude Desktop with the config files. MCP: Add Server offers the workspace-root `.mcp.json` file only when the setting `chat.mcp.workspaceRootConfig.enabled` is on; an existing file works without it.
5. Run `pytest -q`.

## Expected output
```
TOOLS: search_incidents, get_business_partner, credit_blocked_orders, create_incident, add_work_note
credit_blocked_orders: [{"order": "4000002", "customer": "1000101", "amount": "48200.00", "currency": "USD", "delivery": "2026-12-05"}, ...]
get_business_partner: {"BusinessPartner": "1000101", "BusinessPartnerFullName": "Acme Retail (sample)", "Industry": "RETL", "IsMarkedForArchiving": false}
search_incidents: [{"number": "INC0010002", "short_description": "VPN drops every 10 minutes for the Austin office", ...}]
create_incident: {"status": "preview", "will_create": {...}}
create_incident: {"status": "created", "number": "INC0010106", "sys_id": "<32 hex characters>"}
get_business_partner ERROR: Error executing tool get_business_partner: bp_id must be the SAP business partner number (digits only)
```

## Troubleshooting
- ModuleNotFoundError: mcp.server.fastmcp -> You have MCP Python SDK 2.x: FastMCP is now MCPServer (`from mcp.server.mcpserver import MCPServer`)
- The AI host shows no tools -> Use absolute paths in the config and restart the host; check the host's MCP log
- Garbage in the stdio stream -> Never print to stdout in a stdio MCP server: log to stderr (as audit() does)

## Try it yourself
- Add a tool sales_order_status(order) with a read-only hint.
- Expose kb_knowledge articles as a resource template.

## What this lab covers
Build an MCP server that lets an AI assistant work with ServiceNow and SAP safely: few tools, validated inputs, confirmation before writes, an audit trail.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start the mocks
2. Start the MCP server over HTTP
3. Call it
4. Over stdio (what AI hosts use)
5. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, needs a signed-in GitHub Copilot account
- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
