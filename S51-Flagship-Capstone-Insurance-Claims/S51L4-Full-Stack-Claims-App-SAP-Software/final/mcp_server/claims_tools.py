"""MCP server 'claims-tools': the integrations the claims API (and any approved agent) may use.
claim_status -> claims facade (CLM-1998 or the new service) | refer_to_siu -> ServiceNow incident for SIU
post_payment -> finance payments (SAP, simulated)          | lookup_policy -> policy records
Clients are injected (tests use in-process mocks); env vars name the real endpoints."""
from __future__ import annotations

import json
import os
from pathlib import Path

import httpx
from mcp.server.mcpserver import MCPServer

ROOT = Path(__file__).resolve().parents[1]
server = MCPServer("claims-tools", instructions="Integrations for PaddyMaddy auto claims.")
CLIENTS: dict[str, httpx.Client] = {}


def client(name: str) -> httpx.Client:
    if name not in CLIENTS:
        base = {"facade": os.getenv("FACADE_URL", "http://127.0.0.1:8090"), "servicenow": os.getenv("SN_BASE_URL", "http://127.0.0.1:8081"),
                "payments": os.getenv("PAYMENTS_URL", "http://127.0.0.1:8083")}[name]
        auth = (os.getenv("SN_USER", "paddy.admin"), os.getenv("SN_PASSWORD", "change-me-locally")) if name == "servicenow" else None
        CLIENTS[name] = httpx.Client(base_url=base, auth=auth, timeout=20)
    return CLIENTS[name]


@server.tool()
def claim_status(claim_no: str) -> str:
    """Status of a claim from the claims facade, whichever system holds it. Returns JSON."""
    r = client("facade").get(f"/claims/{claim_no}/status")
    return r.text if r.status_code == 200 else json.dumps({"error": r.status_code})


@server.tool()
def refer_to_siu(claim_id: str, policy_no: str, reasons: list[str]) -> str:
    """Open a ServiceNow incident for the special investigations unit. Returns the incident number."""
    r = client("servicenow").post("/api/now/table/incident", json={
        "short_description": f"SIU review: auto claim {claim_id} ({policy_no})", "assignment_group": "SIU",
        "category": "Fraud review", "priority": "2", "description": "; ".join(reasons)})
    r.raise_for_status()
    return r.json()["result"]["number"]


@server.tool()
def post_payment(claim_id: str, payee: str, amount_usd: int) -> str:
    """Post an approved claim payment to finance (SAP, simulated in phase 1). Returns the accounting document."""
    r = client("payments").post("/sap/payments", json={"claim_id": claim_id, "payee": payee, "amount_usd": amount_usd})
    if r.status_code == 409:
        raise ValueError(r.json()["detail"])
    r.raise_for_status()
    return r.json()["AccountingDocument"]


@server.tool()
def lookup_policy(policy_no: str) -> str:
    """Policy schedule (holder, period, vehicle, add-ons). Returns JSON."""
    pols = json.loads((ROOT / "data" / "policies" / "policies.json").read_text(encoding="utf-8"))
    return json.dumps(pols.get(policy_no, {}))


if __name__ == "__main__":
    server.run()
