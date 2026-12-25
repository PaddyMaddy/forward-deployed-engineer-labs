# Building and Securing an MCP Server with Approvals: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match MCP Python SDK, MCP Inspector as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build an MCP server an enterprise would allow: clear tool contracts, approvals for risky actions, authentication with scopes, and an audit trail.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `client_demo.py` | MCP client: in process, over stdio, or over HTTP with tokens; plays the human approver |
| `requirements.txt` | Packages (minimum versions) |
| `test_tickets_server.py` | Tests: schemas, approvals, fail-closed, audit privacy, HTTP 401 and scopes |
| `tickets_server.py` | MCP server: annotated tools, validated inputs, scopes, elicitation approval, audit log, resource, prompt; stdio or HTTP + bearer |
| `config/` | Register the server in Claude Desktop (stdio) |
| `data/` | Sample incidents |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Model Context Protocol: Architecture, Security and Governance"
- The lecture "API, Database and File Tools with Structured JSON Outputs"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the Inspector install Node.js (current LTS).

## Steps (same order as the video)
1. Run the client in process and over stdio.
2. Run the server over HTTP and try the three tokens.
3. Read audit.jsonl.
4. Open the server in the MCP Inspector.
5. Register it in Claude Desktop or VS Code.
6. Run `pytest -q`.

## Expected output
```
== in process
  tool search_tickets readOnly=True destructive=None  args=['query', 'limit']
  tool get_ticket     readOnly=True destructive=None  args=['number']
  tool add_work_note  readOnly=False destructive=False  args=['number', 'note']
  tool close_ticket   readOnly=False destructive=True  args=['number']
  search_tickets({"query": "vpn"}) -> {"count": 1, "tickets": [{"number": "INC0010002", "short_description": "VPN drops every 10 minutes for the Austin office", "priority": "2", "state": "
  get_ticket({"number": "INC10"}) -> ERROR Error executing tool get_ticket: 1 validation error for get_ticketArguments
number
  String should match pattern '^INC\d{7}$' [type=string_pattern_mis
  add_work_note({"number": "INC0010002", "note": "Checked the firewall logs: UDP 4500 blocked."}) -> {"number": "INC0010002", "short_description": "VPN drops every 10 minutes for the Austin office", "priority": "2", "state": "New", "caller": "paddy", 
  [approval form] Close INC0010002 (VPN drops every 10 minutes for the Austin office, priority 2)?  fields=['approve', 'resolution_code']  -> approve=True
  close_ticket({"number": "INC0010002"}) -> {"number": "INC0010002", "short_description": "VPN drops every 10 minutes for the Austin office", "priority": "2", "state": "Closed", "caller": "paddy
  [approval form] Close INC0010003 (Invoice approval email not received, priority 3)?  fields=['approve', 'resolution_code']  -> approve=False
  close_ticket({"number": "INC0010003"}) -> ERROR Error executing tool close_ticket: closing INC0010003 was not approved
  resource tickets://INC0010002 state: Closed

$ python client_demo.py --http 8000   (server started with MCP_DEMO_TOKENS)
== HTTP without a token
  refused: the server answered HTTP 401 Unauthorized before any MCP message (ExceptionGroup)
== HTTP read-only token
  search_tickets({"query": "laptop"}) -> {"count": 1, "tickets": [{"number": "INC0010004", "short_description": "Laptop battery swelling", "priority": "1", "state": "In Progress", "caller": "
  add_work_note({"number": "INC0010004", "note": "Battery swap booked for 14:00."}) -> ERROR Error executing tool add_work_note: missing scope tickets:write
== HTTP read+write token
  search_tickets({"query": "laptop"}) -> {"count": 1, "tickets": [{"number": "INC0010004", "short_description": "Laptop battery swelling", "priority": "1", "state": "In Progress", "caller": "
  add_work_note({"number": "INC0010004", "note": "Battery swap booked for 14:00."}) -> {"number": "INC0010004", "short_description": "Laptop battery swelling", "priority": "1", "state": "In Progress", "caller": "paddy", "work_notes": ["B

$ tail -3 audit.jsonl
{"ts": "2026-12-01T03:20:06", "who": "demo-client", "tool": "access-check", "args": {"scope": "tickets:write"}, "outcome": "denied"}
{"ts": "2026-12-01T03:20:06", "who": "demo-client", "tool": "search_tickets", "args": {"query": "laptop", "limit": 5}, "outcome": "ok"}
{"ts": "2026-12-01T03:20:06", "who": "demo-client", "tool": "add_work_note", "args": {"number": "INC0010004", "chars": 30}, "outcome": "ok"}
```

## Troubleshooting
- `No module named 'mcp.server.fastmcp'` -> MCP SDK 2.x renamed FastMCP to MCPServer (from mcp.server.mcpserver import MCPServer); see the v2 migration guide
- 'Client did not declare the form elicitation capability' -> The host cannot show approval forms; the server fails closed (nothing is closed). Use a host that supports elicitation
- 401 even with a token -> Check MCP_DEMO_TOKENS in the server's terminal and the 'Bearer ' prefix

## Try it yourself
- Add a reassign_ticket tool that needs tickets:write and an approval for P1 tickets.
- Replace DemoTokenVerifier with JWT validation against your identity provider.

## What this lab covers
Build an MCP server an enterprise would allow: clear tool contracts, approvals for risky actions, authentication with scopes, and an audit trail.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. In process and stdio
2. HTTP with bearer tokens (two terminals)
3. MCP Inspector
4. Test

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
