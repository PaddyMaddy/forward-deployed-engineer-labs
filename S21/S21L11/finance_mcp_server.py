"""Finance MCP server: budget, catalog prices and purchase orders (sample data). Inspect it with the MCP Inspector:
npx @modelcontextprotocol/inspector python finance_mcp_server.py"""
import json
from pathlib import Path
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

DATA = json.loads((Path(__file__).parent / "data" / "finance.json").read_text())
POS: list[dict] = []
mcp = MCPServer("paddymaddy-finance", version="1.0.0")


class Budget(BaseModel):
    cost_center: str
    left_usd: int


class Quote(BaseModel):
    sku: str
    quantity: int
    unit_price_usd: int
    total_usd: int
    vendor: str
    needs_approval: bool


class PurchaseOrder(BaseModel):
    po_number: str
    sku: str
    quantity: int
    total_usd: int
    approved_by: str


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def budget_left(cost_center: Annotated[str, Field(pattern="^[A-Z]{2,10}$")]) -> Budget:
    """Remaining budget of a cost center this year."""
    b = DATA["budgets"].get(cost_center)
    if not b:
        raise ToolError(f"unknown cost center {cost_center}")
    return Budget(cost_center=cost_center, left_usd=b["total_usd"] - b["spent_usd"] - sum(p["total_usd"] for p in POS))


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def quote(sku: str, quantity: Annotated[int, Field(ge=1, le=50)]) -> Quote:
    """Price a purchase from the catalog; says whether it needs a human approval."""
    item = DATA["catalog"].get(sku)
    if not item:
        raise ToolError(f"{sku} is not in the catalog")
    total = item["unit_price_usd"] * quantity
    return Quote(sku=sku, quantity=quantity, unit_price_usd=item["unit_price_usd"], total_usd=total, vendor=item["vendor"],
                 needs_approval=total > DATA["approval_limit_usd"])


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False))
def create_purchase_order(sku: str, quantity: Annotated[int, Field(ge=1, le=50)], cost_center: str, approved_by: str = "") -> PurchaseOrder:
    """Raise a purchase order. Orders above the approval limit must name the approver."""
    q = quote(sku, quantity)
    if q.needs_approval and not approved_by:
        raise ToolError(f"USD {q.total_usd:,} is above the approval limit: approved_by is required")
    if q.total_usd > budget_left(cost_center).left_usd:
        raise ToolError("not enough budget")
    po = {"po_number": f"PO-2026-{len(POS) + 1:04d}", "sku": sku, "quantity": quantity, "total_usd": q.total_usd, "approved_by": approved_by or "auto"}
    POS.append(po)
    return PurchaseOrder(**po)


if __name__ == "__main__":
    mcp.run()
