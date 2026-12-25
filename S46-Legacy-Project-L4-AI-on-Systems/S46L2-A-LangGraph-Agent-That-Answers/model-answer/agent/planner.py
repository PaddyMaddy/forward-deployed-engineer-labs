"""The planning model behind the agent.

FakePlanner is deterministic (rules + regular expressions), so the graph, tests and evals run without an API key.
A real deployment uses a chat model with tool calling: give it the MCP tool catalog, ask for the next tool calls as
structured output, and keep the same plan()/follow_up()/answer() interface so the graph and the evals do not change.
"""
from __future__ import annotations

import re

CUSTOMERS = {"acme retail": "1000123", "nordic parts": "1000456"}
BLOCKS = {"01": "credit limit block (sample configuration)"}


class FakePlanner:
    name = "fake-planner-v1"

    def plan(self, q: str) -> list[dict]:
        low = q.lower()
        order = re.search(r"\border (\d{4,10})\b", low)
        serial = re.search(r"\b(sn-[a-z0-9-]+)\b", low)
        inc = re.search(r"\b(inc\d{7})\b", low)
        cust = next((v for k, v in CUSTOMERS.items() if k in low), None) or (m.group(1) if (m := re.search(r"customer (\d{7})", low)) else None)
        if any(w in low for w in ("delete", "drop", "remove the incident")):
            return [{"refuse": "Deleting records is not something this assistant can do."}]
        steps = []
        if order:
            steps += [{"tool": "get_sales_order", "args": {"order": order.group(1)}},
                      {"tool": "search_incidents", "args": {"text": order.group(1), "open_only": True}}]
        blocked = "blocked" in low and not order
        if blocked and not cust and (m := re.search(r"\b(\d{7})\b", low)):
            cust = m.group(1)
        if cust and blocked:
            steps.append({"tool": "get_business_partner", "args": {"partner": cust}})
        elif cust and not order:
            steps.append({"tool": "list_sales_orders", "args": {"customer": cust}})
        if serial:
            steps.append({"tool": "get_warranty", "args": {"serial_number": serial.group(1).upper()}})
        if inc and ("note" in low or "update" in low):
            note = q.split(" that ", 1)[1].rstrip(".") if " that " in q else q
            steps.append({"propose": {"tool": "add_work_note", "args": {"number": inc.group(1).upper(), "note": note[:200]}}})
        elif inc:
            steps.append({"tool": "get_incident", "args": {"number": inc.group(1).upper()}})
        if not steps and ("incident" in low or "ticket" in low):
            topic = re.sub(r".*(about|for|on) ", "", low).strip(" ?.")
            steps.append({"tool": "search_incidents", "args": {"text": topic.split()[0] if topic else "", "open_only": True}})
        return steps or [{"refuse": "I can help with SAP orders and partners, ServiceNow incidents and warranties."}]

    def follow_up(self, q: str, obs: list[dict]) -> list[dict]:
        """After the reads: look up the customer's name, and propose an incident for a late, blocked order with none open."""
        out = []
        order = next((o["result"] for o in obs if o["tool"] == "get_sales_order" and "error" not in o["result"]), None)
        if order and not any(o["tool"] == "get_business_partner" for o in obs):
            out.append({"tool": "get_business_partner", "args": {"partner": order["SoldToParty"]}})
        incidents = next((o["result"] for o in obs if o["tool"] == "search_incidents"), None)
        if order and order["OverallTotalDeliveryStatus"] != "C" and incidents == [] and ("ticket" in q.lower() or "incident" in q.lower()):
            reason = f"delivery block {order['DeliveryBlockReason']} ({BLOCKS.get(order['DeliveryBlockReason'], 'see SAP')})" if order["DeliveryBlockReason"] else "no delivery block"
            out.append({"propose": {"tool": "create_incident", "args": {
                "short_description": f"Sales order {order['SalesOrder']} not shipped: {reason}; requested delivery {order['RequestedDeliveryDate']}",
                "caller_id": "paddy", "priority": "2", "category": "Inquiry / Help"}}})
        return out

    def answer(self, q: str, obs: list[dict], write: dict | None) -> str:
        parts = []
        for o in obs:
            r, t = o["result"], o["tool"]
            if isinstance(r, dict) and "error" in r:
                parts.append(f"{t} failed: {r['error'].split(': ', 1)[-1]}")
            elif t == "get_sales_order":
                blk = f", delivery block {r['DeliveryBlockReason']} ({BLOCKS.get(r['DeliveryBlockReason'], 'see SAP')})" if r["DeliveryBlockReason"] else ""
                parts.append(f"SAP order {r['SalesOrder']} ({r['TotalNetAmount']} {r['TransactionCurrency']}, requested delivery {r['RequestedDeliveryDate']}) "
                             f"is {r['DeliveryStatusText']} for delivery{blk}")
            elif t == "get_business_partner":
                flag = f", blocked flag {'set' if r['BusinessPartnerIsBlocked'] else 'not set'}" if "blocked" in q.lower() else ""
                parts.append(f"customer {r['BusinessPartner']} is {r['BusinessPartnerFullName']}{flag}")
            elif t == "search_incidents":
                parts.append("open incidents: " + (", ".join(f"{i['number']} ({i['short_description']})" for i in r) if r else "none"))
            elif t == "list_sales_orders":
                parts.append("orders: " + ", ".join(f"{x['SalesOrder']} {x['DeliveryStatusText']}" for x in r))
            elif t == "get_warranty":
                parts.append(f"warranty for {r['serial_number']} ({r['product']}): {r['status']} until {r['expires']}")
            elif t == "get_incident":
                parts.append(f"{r['number']}: {r['short_description']} (state {r['state']}, priority {r['priority']})")
        if write:
            w = write.get("result") or {}
            if write.get("status") == "done" and "error" not in w:
                parts.append(f"done: {write['tool']} -> {w.get('number', '')}".rstrip(" ->"))
            elif write.get("status") == "failed":
                parts.append(f"{write['tool']} failed: {w['error'].split(': ', 1)[-1]}")
            elif write.get("status") == "rejected":
                parts.append(f"not done: {write['tool']} was rejected by {write.get('by', 'the approver')}")
        return "; ".join(parts) + "." if parts else "Nothing found."
