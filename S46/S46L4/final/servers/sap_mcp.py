"""MCP server for SAP S/4HANA OData: sales orders and business partners, read-only.

    python -m servers.sap_mcp
Talks to SAP_BASE_URL with the APIKey header: the SAP Business Accelerator Hub sandbox
(https://sandbox.api.sap.com/s4hanacloud, your own API key) or, by default, the local mock on port 9972.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from .common import POLICY, ROOT, limiter, log_call

READ = ToolAnnotations(read_only_hint=True, open_world_hint=True)
WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True, open_world_hint=True)
SO = "/sap/opu/odata/sap/API_SALES_ORDER_SRV"
BP = "/sap/opu/odata/sap/API_BUSINESS_PARTNER"
ORDER_FIELDS = "SalesOrder,SoldToParty,CreationDate,RequestedDeliveryDate,PurchaseOrderByCustomer,TotalNetAmount,TransactionCurrency,OverallSDProcessStatus,OverallTotalDeliveryStatus,DeliveryBlockReason"
STATUS = {"A": "not yet processed", "B": "partially processed", "C": "completely processed", "": "not relevant"}


def http_client(transport: httpx.AsyncBaseTransport | None = None) -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=os.getenv("SAP_BASE_URL", "http://127.0.0.1:9972"), transport=transport, timeout=20,
                        headers={"APIKey": os.getenv("SAP_API_KEY", "local-mock-key"), "Accept": "application/json"})


def odata_date(v: str) -> str:
    m = re.match(r"/Date\((\d+)", v or "")
    return datetime.fromtimestamp(int(m.group(1)) / 1000, tz=timezone.utc).date().isoformat() if m else ""


def tidy(o: dict) -> dict:
    o = {k: v for k, v in o.items() if k != "__metadata"}
    for k in ("CreationDate", "RequestedDeliveryDate"):
        if k in o:
            o[k] = odata_date(o[k])
    if "OverallTotalDeliveryStatus" in o:
        o["DeliveryStatusText"] = STATUS.get(o["OverallTotalDeliveryStatus"], o["OverallTotalDeliveryStatus"])
    return o


def build(http: httpx.AsyncClient | None = None) -> MCPServer:
    http = http or http_client()
    rl = limiter("sap")
    bp_fields = ",".join(POLICY["sap"]["services"]["API_BUSINESS_PARTNER"]["fields"])
    mcp = MCPServer("sap", instructions="SAP sales orders and business partners (read-only OData).")

    async def get(tool: str, url: str, args: dict, params: dict) -> dict:
        rl.take()
        r = await http.get(url, params={**params, "$format": "json"})
        log_call("sap", tool, args, str(r.status_code))
        if r.status_code >= 400:
            raise ToolError(f"SAP {r.status_code}: {r.json().get('error', {}).get('message', {}).get('value', r.text)}")
        return r.json()["d"]

    @mcp.tool(annotations=READ)
    async def list_sales_orders(customer: str = "", top: int = 10) -> list[dict]:
        """List sales orders, optionally for one customer (SAP business partner number)."""
        params = {"$top": min(top, 50), "$select": ORDER_FIELDS}
        if customer:
            params["$filter"] = f"SoldToParty eq '{customer}'"
        return [tidy(o) for o in (await get("list_sales_orders", f"{SO}/A_SalesOrder", {"customer": customer}, params))["results"]]

    @mcp.tool(annotations=READ)
    async def get_sales_order(order: str) -> dict:
        """Get one sales order with its delivery status."""
        return tidy(await get("get_sales_order", f"{SO}/A_SalesOrder('{order}')", {"order": order}, {"$select": ORDER_FIELDS}))

    @mcp.tool(annotations=READ)
    async def get_business_partner(partner: str) -> dict:
        """Get a business partner's name and block status (no addresses or contacts)."""
        return tidy(await get("get_business_partner", f"{BP}/A_BusinessPartner('{partner}')", {"partner": partner}, {"$select": bp_fields}))

    @mcp.tool(annotations=WRITE)
    async def request_delivery_unblock(order: str, reason: str) -> dict:
        """Ask SAP to remove the delivery block of a sales order.
        SAP_WRITE_MODE=simulate (default; the sandbox is read-only): validates the order and records the exact request
        that would be sent, labelled SIMULATED. SAP_WRITE_MODE=live sends it (needs a write-enabled S/4HANA system)."""
        current = tidy(await get("request_delivery_unblock", f"{SO}/A_SalesOrder('{order}')", {"order": order}, {"$select": ORDER_FIELDS}))
        if not current.get("DeliveryBlockReason"):
            raise ToolError(f"sales order {order} has no delivery block")
        request = {"method": "PATCH", "url": f"{SO}/A_SalesOrder('{order}')", "headers": {"If-Match": "<ETag from the GET>", "x-csrf-token": "<fetched first>"},
                   "body": {"DeliveryBlockReason": ""}}
        if os.getenv("SAP_WRITE_MODE", "simulate") != "live":
            entry = {"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "label": "SIMULATED", "order": order,
                     "reason": reason, "would_send": request, "block_before": current["DeliveryBlockReason"]}
            sim = Path(os.getenv("SAP_SIM_LOG", ROOT / "out" / "sap-simulated-writes.jsonl"))
            sim.parent.mkdir(parents=True, exist_ok=True)
            with sim.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")
            log_call("sap", "request_delivery_unblock", {"order": order}, "SIMULATED")
            return {"status": "SIMULATED", "order": order, "note": "sandbox is read-only: nothing changed in SAP", "would_send": request}
        rl.take()
        first = await http.get(request["url"], params={"$select": "SalesOrder", "$format": "json"}, headers={"x-csrf-token": "fetch"})
        if first.status_code >= 400:
            raise ToolError(f"SAP {first.status_code}: could not read order {order} before the change")
        etag = first.headers.get("etag") or first.json()["d"].get("__metadata", {}).get("etag", "")
        rl.take()
        r = await http.patch(request["url"], json=request["body"], headers={"If-Match": etag, "x-csrf-token": first.headers.get("x-csrf-token", "")})
        log_call("sap", "request_delivery_unblock", {"order": order}, str(r.status_code))
        if r.status_code >= 400:
            raise ToolError(f"SAP {r.status_code}: {r.json().get('error', {}).get('message', {}).get('value', r.text)}")
        return {"status": "DONE", "order": order}

    return mcp


if __name__ == "__main__":
    build().run()
