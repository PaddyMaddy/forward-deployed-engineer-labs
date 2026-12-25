# The Full-Stack Claims App and Its SAP, ServiceNow, Legacy Integrations: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python/Java, LangGraph, MCP, pgvector, Next.js as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Wire an AI decision into the systems of record through an MCP server, keep humans in charge of every payment, and record why.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "AI Claims Intake: Documents, Images, Voice Notes and Policy RAG". Work here. |
| `final/claims_api/` | Claims API |
| `final/mcp_server/` | Integration tools |
| `final/integrations/` | Mock SAP payments |
| `final/servicenow/` | Shared mock ServiceNow |
| `final/web/` | Next.js claims app (npm install) |
| `final/scripts/demo_flow.py` | Whole flow in one process |

## Prerequisites
- The lecture "AI Claims Intake: Documents, Images, Voice Notes and Policy RAG" (starts from its final/)

## Setup
1. Open a terminal in `final/` (or `starter/` to build it yourself).
2. uv venv; .venv\Scripts\activate (Windows) or source .venv/bin/activate, then uv pip install -r requirements.txt.
3. For the web app: Node.js 22 LTS, `npm install` in `web/`.

## Steps (same order as the video)
1. Build the MCP tools.
2. Build the claims API.
3. Run the demo flow.
4. Use the web app.
5. Run the tests.

## Expected output
```
CP-001 -> MC-2026-900001 ... route=fast_track ...
   approved ... SAP document 1900000001
CP-003 -> ... route=siu ... siu_ticket=INC0010106
$ pytest -q
17 passed
```

## Troubleshooting
- 502 'post_payment failed' -> The payments mock refuses a second payment for the same claim (idempotency)

## Try it yourself
- Add a 'request documents' action that emails the customer through a tool.
- Expose the same MCP server to Claude Desktop and ask for a claim's status.

## What this lab covers
Wire an AI decision into the systems of record through an MCP server, keep humans in charge of every payment, and record why.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. The MCP server (terminal 1)
3. The whole flow in one process (terminal 2)
4. The claims web app
5. Tests (project folder)
6. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- ServiceNow PDI incident list: INC0010106 exists only in the local mock

See `CHANGES.md` for what was corrected compared with the first version of these files.
