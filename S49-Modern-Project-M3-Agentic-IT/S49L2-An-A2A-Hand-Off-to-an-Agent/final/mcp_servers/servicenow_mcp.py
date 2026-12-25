"""ServiceNow MCP server: the agents reach ServiceNow ONLY through these tools (Table API underneath).

Run as stdio (for Claude Desktop, VS Code, any MCP host):  python -m mcp_servers.servicenow_mcp
Run over Streamable HTTP:                                  python -m mcp_servers.servicenow_mcp --http --port 9100
Config: SN_BASE_URL (default http://127.0.0.1:8081, the mock), SN_USER, SN_PASSWORD.
"""
from __future__ import annotations

import logging
import os
import re
import sys

import httpx
from mcp.server.mcpserver import MCPServer

for _name in ("httpx", "httpx2"):
    logging.getLogger(_name).setLevel(logging.WARNING)       # keep request lines out of the console

server = MCPServer("servicenow", instructions="Read and update ServiceNow incidents and knowledge articles for PaddyMaddy IT.")
HTTP: httpx.Client | None = None          # tests inject a client wired to the mock
INC = re.compile(r"^INC\d{7}$")
FIELDS = "sys_id,number,short_description,priority,state,category,assignment_group,caller_id,work_notes"


def http() -> httpx.Client:
    global HTTP
    if HTTP is None:
        HTTP = httpx.Client(base_url=os.getenv("SN_BASE_URL", "http://127.0.0.1:8081"), timeout=20,
                            auth=(os.getenv("SN_USER", "paddy.admin"), os.getenv("SN_PASSWORD", "change-me-locally")))
    return HTTP


def _one(number: str) -> dict:
    if not INC.match(number):
        raise ValueError(f"not an incident number: {number!r}")
    r = http().get("/api/now/table/incident", params={"sysparm_query": f"number={number}", "sysparm_limit": 1, "sysparm_fields": FIELDS})
    r.raise_for_status()
    rows = r.json()["result"]
    if not rows:
        raise ValueError(f"{number} not found")
    return rows[0]


@server.tool()
def get_incident(number: str) -> dict:
    """Get one incident by number (e.g. INC0010002)."""
    return _one(number)


@server.tool()
def search_incidents(text: str, active_only: bool = True) -> list[dict]:
    """Search incidents whose short description contains the text."""
    q = f"short_descriptionLIKE{text}" + ("^state!=6^state!=7" if active_only else "") + "^ORDERBYnumber"
    r = http().get("/api/now/table/incident", params={"sysparm_query": q, "sysparm_limit": 20, "sysparm_fields": "number,short_description,priority,state"})
    r.raise_for_status()
    return r.json()["result"]


@server.tool()
def add_work_note(number: str, note: str) -> dict:
    """Append a work note (visible to IT only) to an incident."""
    inc = _one(number)
    r = http().patch(f"/api/now/table/incident/{inc['sys_id']}", json={"work_notes": note[:4000]})
    r.raise_for_status()
    return {"number": number, "ok": True}


@server.tool()
def update_incident(number: str, assignment_group: str | None = None, state: str | None = None, priority: str | None = None) -> dict:
    """Update assignment group, state (1 New, 2 In Progress, 3 On Hold, 6 Resolved) or priority. Returns the old values."""
    inc = _one(number)
    changes = {k: v for k, v in {"assignment_group": assignment_group, "state": state, "priority": priority}.items() if v is not None}
    r = http().patch(f"/api/now/table/incident/{inc['sys_id']}", json=changes)
    r.raise_for_status()
    return {"number": number, "changed": changes, "previous": {k: inc.get(k) for k in changes}}


@server.tool()
def search_kb(text: str) -> list[dict]:
    """Search published knowledge articles."""
    r = http().get("/api/now/table/kb_knowledge", params={"sysparm_query": f"short_descriptionLIKE{text}^workflow_state=published",
                                                           "sysparm_fields": "number,short_description,text"})
    r.raise_for_status()
    return r.json()["result"]


if __name__ == "__main__":
    if "--http" in sys.argv:
        import uvicorn
        port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 9100
        uvicorn.run(server.streamable_http_app(), host="127.0.0.1", port=port)
    else:
        server.run()
