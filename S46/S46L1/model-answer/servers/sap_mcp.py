"""MCP server for SAP S/4HANA OData: sales orders and business partners, read-only.

    python -m servers.sap_mcp
Talks to SAP_BASE_URL with the APIKey header: the SAP Business Accelerator Hub sandbox
(https://sandbox.api.sap.com/s4hanacloud, your own API key) or, by default, the local mock on port 9972.
"""
from __future__ import annotations

import os
import re
from datetime import datetime, timezone

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from .common import POLICY, limiter, log_call

READ = ToolAnnotations(read_only_hint=True, open_world_hint=True)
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
    blocked_fields = ",".join(POLICY["sap"]["services"]["API_SALES_ORDER_SRV"]["blocked_order_fields"])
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
    async def list_blocked_orders(customer: str) -> list[dict]:
        """List one customer's sales orders that have a delivery block (SAP business partner number)."""
        params = {"$top": 50, "$select": blocked_fields, "$filter": f"SoldToParty eq '{customer}'"}
        found = await get("list_blocked_orders", f"{SO}/A_SalesOrder", {"customer": customer}, params)
        return [tidy(o) for o in found["results"] if o["DeliveryBlockReason"]]

    @mcp.tool(annotations=READ)
    async def get_sales_order(order: str) -> dict:
        """Get one sales order with its delivery status."""
        return tidy(await get("get_sales_order", f"{SO}/A_SalesOrder('{order}')", {"order": order}, {"$select": ORDER_FIELDS}))

    @mcp.tool(annotations=READ)
    async def get_business_partner(partner: str) -> dict:
        """Get a business partner's name and block status (no addresses or contacts)."""
        return tidy(await get("get_business_partner", f"{BP}/A_BusinessPartner('{partner}')", {"partner": partner}, {"$select": bp_fields}))

    return mcp


if __name__ == "__main__":
    build().run()
