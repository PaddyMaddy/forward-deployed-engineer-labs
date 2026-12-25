"""Multi-agent enterprise assistant (LangGraph): a supervisor coordinates an inventory agent (talks A2A to the warehouse
agent) and a finance agent (uses the finance MCP server), with a human approval before any purchase order above the limit."""
from __future__ import annotations

import json
import operator
import re
from typing import Annotated, TypedDict

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

import finance_mcp_server
import inventory_agent
from connectors import a2a_tool, mcp_tools
from fake_llm import get_chat_model, tool_call

WAREHOUSE_CARD = inventory_agent.card(9999)
ask_inventory = a2a_tool(inventory_agent.app(9999), WAREHOUSE_CARD, "ask_inventory", "Ask the PaddyMaddy warehouse agent about stock.")
FINANCE_TOOLS = mcp_tools(finance_mcp_server.mcp)


def worker_rules(messages, tools):
    """Offline stand-in for both specialist agents: call the tools the sub-task needs, then return their results."""
    task = next(m.content for m in messages if isinstance(m, HumanMessage))
    done = [m for m in messages if isinstance(m, ToolMessage)]
    if done:
        return json.dumps({m.name: (json.loads(m.content) if m.content.startswith("{") else m.content) for m in done})
    names = [t["function"]["name"] for t in tools]
    sku, qty = re.search(r"[A-Z]{3}-[A-Z]{3}-\d+", task).group(0), re.search(r"\b(\d+) units?\b", task)
    if "ask_inventory" in names:
        return AIMessage("", tool_calls=[tool_call("ask_inventory", request=f"How many {sku} are available?")])
    if task.startswith("Create"):
        by = re.search(r"approved by (\w+)", task).group(1)
        return AIMessage("", tool_calls=[tool_call("create_purchase_order", sku=sku, quantity=int(qty.group(1)), cost_center="IT", approved_by=by)])
    return AIMessage("", tool_calls=[tool_call("budget_left", cost_center="IT"), tool_call("quote", sku=sku, quantity=int(qty.group(1)))])


inventory_worker = create_agent(get_chat_model(worker_rules), [ask_inventory], name="inventory_agent",
                                system_prompt="You check stock with the warehouse agent. Report numbers exactly.")
finance_worker = create_agent(get_chat_model(worker_rules), FINANCE_TOOLS, name="finance_agent",
                              system_prompt="You handle budgets, quotes and purchase orders with the finance tools. Never skip an approval.")


class State(TypedDict, total=False):
    request: str
    sku: str
    needed: int
    findings: dict
    log: Annotated[list[str], operator.add]
    answer: str


async def run_worker(agent, task: str) -> dict:
    out = await agent.ainvoke({"messages": [{"role": "user", "content": task}]})
    return json.loads(out["messages"][-1].content)


def parse(s: State):
    sku = "LAP-DEV-16" if re.search(r"developer laptop", s["request"], re.I) else "LAP-STD-14"
    n = int(re.search(r"\b(\d+)\b", s["request"]).group(1))
    return {"sku": sku, "needed": n, "findings": {}, "log": [f"supervisor: need {n} x {sku}"]}


async def inventory(s: State):
    r = await run_worker(inventory_worker, f"Check stock of {s['sku']}.")
    inv = r["ask_inventory"]
    avail = next(a["available"] for a in inv["artifacts"] if isinstance(a, dict))
    return {"findings": {**s["findings"], "available": int(avail)}, "log": [f"inventory_agent -> A2A warehouse: {int(avail)} available ({inv['state']})"]}


def route_after_inventory(s: State) -> str:
    return "reserve" if s["findings"]["available"] >= s["needed"] else "finance_quote"


async def reserve(s: State):
    return {"answer": f"{s['needed']} x {s['sku']} are in stock; ask the warehouse to reserve them.", "log": ["supervisor: enough stock"]}


async def finance_quote(s: State):
    short = s["needed"] - s["findings"]["available"]
    r = await run_worker(finance_worker, f"Quote {short} units of {s['sku']} for the IT cost center and check the budget.")
    q, b = r["quote"], r["budget_left"]
    return {"findings": {**s["findings"], "quote": q, "budget_left": b["left_usd"]},
            "log": [f"finance_agent -> MCP budget_left: USD {b['left_usd']:,}; quote: {q['quantity']} x USD {q['unit_price_usd']:,} = USD {q['total_usd']:,} (approval {'needed' if q['needs_approval'] else 'not needed'})"]}


def approval(s: State):
    q = s["findings"]["quote"]
    if q["total_usd"] > s["findings"]["budget_left"]:
        return Command(goto=END, update={"answer": "Not enough IT budget for this purchase.", "log": ["supervisor: over budget"]})
    decision = interrupt({"action": "create_purchase_order", "quote": q, "budget_left": s["findings"]["budget_left"]}) if q["needs_approval"] \
        else {"approve": True, "by": "auto"}
    if not decision.get("approve"):
        return Command(goto=END, update={"answer": f"Purchase not approved by {decision.get('by', 'the approver')}.", "log": ["approval: denied"]})
    return Command(goto="finance_po", update={"findings": {**s["findings"], "approved_by": decision["by"]}, "log": [f"approval: approved by {decision['by']}"]})


async def finance_po(s: State):
    q = s["findings"]["quote"]
    r = await run_worker(finance_worker, f"Create a purchase order for {q['quantity']} units of {q['sku']}, approved by {s['findings']['approved_by']}.")
    po = r["create_purchase_order"]
    return {"answer": f"{s['findings']['available']} {s['sku']} in stock, so I raised {po['po_number']} for {po['quantity']} units "
                      f"(USD {po['total_usd']:,}, approved by {po['approved_by']}, vendor {q['vendor']}).",
            "log": [f"finance_agent -> MCP create_purchase_order: {po['po_number']}"]}


def build():
    g = StateGraph(State)
    for name, fn in [("parse", parse), ("inventory", inventory), ("reserve", reserve), ("finance_quote", finance_quote),
                     ("approval", approval), ("finance_po", finance_po)]:
        g.add_node(name, fn)
    g.add_edge(START, "parse")
    g.add_edge("parse", "inventory")
    g.add_conditional_edges("inventory", route_after_inventory, ["reserve", "finance_quote"])
    g.add_edge("finance_quote", "approval")
    g.add_edge("reserve", END)
    g.add_edge("finance_po", END)
    return g.compile(checkpointer=InMemorySaver())
