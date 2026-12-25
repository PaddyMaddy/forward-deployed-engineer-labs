"""MCP server for ServiceNow incidents (Table API), running as a least-privilege service account.

    python -m servers.servicenow_mcp                     # stdio (what an MCP host such as an IDE or the agent starts)
Talks to SN_INSTANCE_URL (a PDI) or, by default, the local mock ServiceNow (start it on port 9971).
Read tools are always on; write tools work only with ALLOW_WRITES=true, and only on the fields the policy allows.
"""
from __future__ import annotations

import os

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from .common import POLICY, limiter, log_call, writes_enabled

P = POLICY["servicenow"]["tables"]
READ = ToolAnnotations(read_only_hint=True, open_world_hint=True)
WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)


def http_client(transport: httpx.AsyncBaseTransport | None = None) -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=os.getenv("SN_INSTANCE_URL", "http://127.0.0.1:9971"), transport=transport, timeout=15,
                        auth=(os.getenv("SN_USER", "paddy.admin"), os.getenv("SN_PASSWORD", "change-me-locally")),
                        headers={"Accept": "application/json"})


def build(http: httpx.AsyncClient | None = None) -> MCPServer:
    http = http or http_client()
    rl = limiter("servicenow")
    mcp = MCPServer("servicenow", instructions="ServiceNow incidents for the FDE agent. Read freely; writes need ALLOW_WRITES and human approval upstream.")

    async def call(tool: str, method: str, url: str, args: dict, **kw) -> dict:
        rl.take()
        r = await http.request(method, url, **kw)
        log_call("servicenow", tool, args, str(r.status_code))
        if r.status_code >= 400:
            raise ToolError(f"ServiceNow {r.status_code}: {r.json().get('error', {}).get('message', r.text)}")
        return r.json()["result"]

    @mcp.tool(annotations=READ)
    async def search_incidents(text: str = "", open_only: bool = True, limit: int = 10) -> list[dict]:
        """Find incidents whose short description contains `text` (open ones only by default)."""
        q = (f"short_descriptionLIKE{text}" if text else "") + ("^state!=6^state!=7" if open_only else "") + "^ORDERBYnumber"
        return await call("search_incidents", "GET", "/api/now/table/incident", {"text": text, "open_only": open_only},
                    params={"sysparm_query": q.lstrip("^"), "sysparm_limit": min(limit, 50), "sysparm_fields": ",".join(["sys_id"] + P["incident"]["read"])})

    @mcp.tool(annotations=READ)
    async def get_incident(number: str) -> dict:
        """Get one incident by number (for example INC0010001)."""
        rows = await call("get_incident", "GET", "/api/now/table/incident", {"number": number},
                    params={"sysparm_query": f"number={number}", "sysparm_limit": 1, "sysparm_fields": ",".join(["sys_id"] + P["incident"]["read"])})
        if not rows:
            raise ToolError(f"incident {number} not found")
        return rows[0]

    @mcp.tool(annotations=WRITE)
    async def create_incident(short_description: str, caller_id: str, priority: str = "3", category: str = "Inquiry / Help") -> dict:
        """Create an incident. Needs ALLOW_WRITES=true (and, in the agent, a human approval)."""
        if not writes_enabled():
            raise ToolError("writes are disabled for this service account (ALLOW_WRITES is not true)")
        body = {"short_description": short_description, "caller_id": caller_id, "priority": priority, "category": category}
        rec = await call("create_incident", "POST", "/api/now/table/incident", body, json=body)
        return {k: rec.get(k) for k in ("sys_id", "number", "short_description", "priority", "state")}

    @mcp.tool(annotations=WRITE)
    async def add_work_note(number: str, note: str) -> dict:
        """Add a work note to an incident. Needs ALLOW_WRITES=true."""
        if not writes_enabled():
            raise ToolError("writes are disabled for this service account (ALLOW_WRITES is not true)")
        sys_id = (await get_incident(number))["sys_id"]
        rec = await call("add_work_note", "PATCH", f"/api/now/table/incident/{sys_id}", {"number": number}, json={"work_notes": note})
        return {"number": rec.get("number"), "work_notes": rec.get("work_notes", "")[-200:]}

    return mcp


if __name__ == "__main__":
    build().run()
