"""PaddyMaddy enterprise MCP server: puts ServiceNow (Table API) and SAP S/4HANA (OData) behind a small, safe set of tools.

Design rules shown in the demo:
- few, task-shaped tools (not one tool per endpoint); read tools are marked read-only
- inputs validated (incident numbers, BP ids); a ToolError message goes back to the model, a crash stays on the server
- results trimmed to the fields an AI needs
- the write tool needs confirm=true: without it the tool returns a preview, so a person approves the change
- one audit line per call to stderr (stdout belongs to the MCP protocol when the server runs over stdio)

Run over stdio (Claude Desktop, VS Code, any MCP client):   python enterprise_mcp.py
Run over Streamable HTTP:                                    python enterprise_mcp.py --http --port 8000   (endpoint /mcp)
MCP Python SDK 2.x: FastMCP from SDK 1.x is now MCPServer (mcp.server.mcpserver).
"""
from __future__ import annotations

import json
import re
import sys
import time

from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from clients.sap_client import SapODataClient, parse_odata_date
from clients.servicenow_client import ServiceNowClient
from settings import Settings

S = Settings()
mcp = MCPServer("paddymaddy-enterprise", instructions=(
    "Tools for PaddyMaddy's ServiceNow incidents and SAP S/4HANA business partners and sales orders. "
    "Always look records up before changing them. create_incident needs confirm=true after the user agrees."))
_clients: dict[str, object] = {}
INC = re.compile(r"^INC\d{7}$")
BP = re.compile(r"^\d{1,10}$")


def sn() -> ServiceNowClient:
    return _clients.setdefault("sn", ServiceNowClient(S.sn_url, S.sn_user, S.sn_password))


def sap() -> SapODataClient:
    return _clients.setdefault("sap", SapODataClient(S.sap_base, S.sap_key))


def audit(tool: str, args: dict, outcome: str) -> None:
    print(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "tool": tool, "args": args, "outcome": outcome}),
          file=sys.stderr, flush=True)


READ = ToolAnnotations(read_only_hint=True, open_world_hint=True)


@mcp.tool(annotations=READ)
def search_incidents(text: str = "", priority: int | None = None, limit: int = 5) -> list[dict]:
    """Find active ServiceNow incidents. text matches the short description; priority 1 (critical) to 5 (planning)."""
    q = ["active!=false"] + ([f"short_descriptionLIKE{text}"] if text else []) + ([f"priority={priority}"] if priority else [])
    rows = sn().incidents("^".join(q) + "^ORDERBYnumber", limit=min(limit, 20),
                          fields="number,short_description,priority,state,assignment_group")
    audit("search_incidents", {"text": text, "priority": priority}, f"{len(rows)} rows")
    return rows


@mcp.tool(annotations=READ)
def get_business_partner(bp_id: str) -> dict[str, Any]:
    """Read one SAP business partner (customer or supplier) by its number, e.g. 1000101."""
    if not BP.match(bp_id):
        raise ToolError("bp_id must be the SAP business partner number (digits only)")
    bp = sap().business_partner(bp_id)
    audit("get_business_partner", {"bp_id": bp_id}, "ok")
    return {k: bp[k] for k in ("BusinessPartner", "BusinessPartnerFullName", "Industry", "IsMarkedForArchiving")}


@mcp.tool(annotations=READ)
def credit_blocked_orders() -> list[dict]:
    """List SAP sales orders whose credit check failed (TotalCreditCheckStatus = 'B')."""
    rows = [{"order": o["SalesOrder"], "customer": o["SoldToParty"], "amount": o["TotalNetAmount"],
             "currency": o["TransactionCurrency"], "delivery": str(parse_odata_date(o["RequestedDeliveryDate"]))}
            for o in sap().credit_blocked_orders()]
    audit("credit_blocked_orders", {}, f"{len(rows)} rows")
    return rows


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False))
def create_incident(short_description: str, priority: int = 3, confirm: bool = False) -> dict[str, Any]:
    """Create a ServiceNow incident. Call first with confirm=false to get a preview, show it to the user,
    and call again with confirm=true only after the user agrees."""
    if not 5 <= len(short_description) <= 160:
        raise ToolError("short_description must be 5-160 characters")
    if priority not in (1, 2, 3, 4, 5):
        raise ToolError("priority must be 1-5")
    preview = {"short_description": short_description, "priority": str(priority), "caller_id": "paddy",
               "assignment_group": "PaddyMaddy Service Desk"}
    if not confirm:
        audit("create_incident", preview, "preview only")
        return {"status": "preview", "will_create": preview, "next": "ask the user, then call again with confirm=true"}
    rec = sn().create_incident(**preview)
    audit("create_incident", preview, rec["number"])
    return {"status": "created", "number": rec["number"], "sys_id": rec["sys_id"]}


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False))
def add_work_note(number: str, note: str) -> dict[str, Any]:
    """Add a work note to an incident, e.g. INC0010002."""
    if not INC.match(number):
        raise ToolError("number must look like INC0010002")
    rows = sn().incidents(f"number={number}", limit=1, fields="sys_id,number")
    if not rows:
        raise ToolError(f"{number} not found")
    sn().add_work_note(rows[0]["sys_id"], note[:2000])
    audit("add_work_note", {"number": number}, "ok")
    return {"status": "noted", "number": number}


@mcp.resource("servicenow://incident/{number}")
def incident_resource(number: str) -> str:
    """One incident as JSON, for clients that attach resources as context."""
    rows = sn().incidents(f"number={number}", limit=1, fields="number,short_description,priority,state,work_notes")
    return json.dumps(rows[0] if rows else {"error": "not found"}, indent=2)


@mcp.prompt()
def triage(number: str) -> str:
    """A reusable prompt: triage one incident with the tools above."""
    return (f"Triage incident {number}: read it with search_incidents, check whether a related SAP customer is "
            "affected, propose a priority with one sentence of reasoning, and add a work note only after I agree.")


if __name__ == "__main__":
    if "--http" in sys.argv:
        port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8000
        mcp.run("streamable-http", host="127.0.0.1", port=port)
    else:
        mcp.run()
