# MCP Servers for ServiceNow and SAP with Least-Privilege Accounts: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match ServiceNow PDI, SAP Business Accelerator Hub sandbox, local SOAP service, MCP SDK as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Expose enterprise systems to agents safely: one MCP server per system, a service account with only the rights it needs, read and write tools marked as such, rate limits and a call log.

## What's inside
| Folder / file | What it is |
|---|---|
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- MCP basics
- The lecture "Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes" (mock ServiceNow)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. A ServiceNow PDI and an SAP Business Accelerator Hub account are optional: copy .env.example to .env and fill in your own instance and API key.

## Steps (same order as the video)
1. Read the policy file.
2. Read the three MCP servers.
3. Run `python -m servers.try_servers`.
4. Start the mock ServiceNow and run `python -m servers.try_stdio`.
5. Run `pytest -q`.

## Expected output
```
[servicenow] search_incidents (read-only), get_incident (read-only), create_incident (WRITE), add_work_note (WRITE)
[sap] list_sales_orders (read-only), get_sales_order (read-only), get_business_partner (read-only)
[warranty] get_warranty (read-only)
...
search_incidents 'VPN' -> ['INC0010002']
create_incident -> True Error executing tool create_incident: writes are disabled for this service account (ALLOW_WRITES is not true)
get_warranty SN-ACME-0042 -> {'serial_number': 'SN-ACME-0042', 'status': 'ACTIVE', 'expires': '2027-03-31', 'product': 'Checkout scanner X2'}
```

## Troubleshooting
- ImportError: mcp.server.fastmcp -> You have MCP SDK 2.x: FastMCP is now MCPServer (from mcp.server.mcpserver import MCPServer)
- 401 from SAP -> Add your API key as SAP_API_KEY (APIKey header)
- ServiceNow 401 on a PDI -> Check the service account's password and roles; PDIs that sleep must be woken in the developer portal

## Try it yourself
- Add a get_user tool that returns only name and user_name.
- Lower the ServiceNow rate to 0.5 per second and watch the rate-limit error.

## What this lab covers
Expose enterprise systems to agents safely: one MCP server per system, a service account with only the rights it needs, read and write tools marked as such, rate limits and a call log.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. In-process tour
3. Over stdio (two terminals)
4. Mocks as servers (optional)
5. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Time / access: a ServiceNow personal developer instance is not guaranteed to be available and inactive ones are reclaimed
- Time / access: the svc_fde_agent roles in the PDI
- Licence: the SAP Business Accelerator Hub sandbox needs a personal API key (Show API Key would put a key on screen)
- Licence: the sandbox's OData answer needs the same personal key

See `CHANGES.md` for what was corrected compared with the first version of these files.
