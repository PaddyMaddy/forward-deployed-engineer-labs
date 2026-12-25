"""A refund agent traced with LangSmith. Two configurations to compare cost, and a bug to find in the traces.
python agent.py --config A --buggy     first version: big model, long prompt, and a tool bug (lower-case order ids)
python agent.py --config A             bug fixed
python agent.py --config B             tuned: small model, short prompt, policy only when needed
Tracing: set LANGSMITH_TRACING=true and LANGSMITH_API_KEY (LangSmith), or LANGSMITH_ENDPOINT=http://127.0.0.1:8085 for the
local collector. Nothing else in the code is LangSmith-specific: LangChain and LangGraph trace themselves."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langsmith import traceable, tracing_context

from fake_llm import RuleChatModel, get_chat_model, tool_call

DATA = Path(__file__).parent / "data"
ORDERS = json.loads((DATA / "orders.json").read_text())
POLICY = (DATA / "refund_policy.md").read_text()
BUGGY = {"on": False}
CONFIGS = {
    "A": {"model": "gpt-6.2-sol", "system": "You are PaddyMaddy's refund assistant. Be thorough and careful. Think about every rule. "
                                             "Here is the full refund policy, read it every time:\n" + POLICY * 3 +
                                             "\nAlways read the policy with the tool too, then decide."},
    "B": {"model": "gpt-6-luna", "system": "You decide refunds. Look up the order, read the policy tool once, then act."},
}


@tool
def lookup_order(order_id: str) -> str:
    """Get an order by id, e.g. SO-1002."""
    key = order_id if BUGGY["on"] else order_id.strip().upper()          # the bug: no normalization of the id
    return json.dumps({"order_id": key, **ORDERS[key]})


@tool
def read_refund_policy() -> str:
    """The refund policy."""
    return POLICY


@tool
def issue_refund(order_id: str, amount_usd: int, reason: str) -> str:
    """Issue a refund (sample: only recorded, no money moves)."""
    return f"refund of USD {amount_usd:,} recorded for {order_id} ({reason})"


def rules(messages, tools):
    """Offline stand-in for the model. It keeps retrying a failing tool call, as a careless agent would."""
    text = next(m.content for m in messages if isinstance(m, HumanMessage))
    order = re.search(r"so-\d{4}", text, re.I).group(0)
    tm = [m for m in messages if isinstance(m, ToolMessage)]
    last = tm[-1] if tm else None
    if not tm or (last.name == "lookup_order" and last.status == "error"):
        return AIMessage("", tool_calls=[tool_call("lookup_order", order_id=order)])
    o = json.loads(next(m.content for m in tm if m.name == "lookup_order" and m.status != "error"))
    if not any(m.name == "read_refund_policy" for m in tm):
        return AIMessage("", tool_calls=[tool_call("read_refund_policy")])
    if any(m.name == "issue_refund" for m in tm):
        return f"Done: {tm[-1].content}."
    dup = "twice" in text
    if o["amount_usd"] > 2500:
        return f"{o['order_id']} needs a supervisor (USD {o['amount_usd']:,} is above USD 2,500)."
    if dup or o["status"] == "pending" or (o["status"] == "delivered" and o["days_since_delivery"] <= 30):
        reason = "duplicate charge" if dup else "canceled before shipping" if o["status"] == "pending" else "damaged or wrong goods"
        return AIMessage("", tool_calls=[tool_call("issue_refund", order_id=o["order_id"], amount_usd=o["amount_usd"], reason=reason)])
    if o["status"] == "shipped":
        return f"{o['order_id']} is shipped and late: no refund; offered a delivery-fee credit."
    return f"{o['order_id']} was delivered {o['days_since_delivery']} days ago: outside the 30-day window, no refund."


def build(config: str):
    model = get_chat_model(rules)
    if isinstance(model, RuleChatModel):
        model = model.model_copy(update={"model_name": CONFIGS[config]["model"]})   # name used for cost in the traces
    return create_agent(model, [lookup_order, read_refund_policy, issue_refund], system_prompt=CONFIGS[config]["system"],
                        middleware=[ToolCallLimitMiddleware(tool_name="lookup_order", run_limit=3, exit_behavior="end")],
                        name=f"refund-agent-{config}")


@traceable(name="handle_ticket", run_type="chain")
def handle(agent, ticket: dict) -> str:
    out = agent.invoke({"messages": [{"role": "user", "content": ticket["text"]}]})
    return out["messages"][-1].content


def run(config: str, buggy: bool) -> list[str]:
    BUGGY["on"] = buggy
    agent, answers = build(config), []
    tickets = json.loads((DATA / "tickets.json").read_text())
    with tracing_context(tags=[f"config-{config}"] + (["buggy"] if buggy else []), metadata={"config": config, "buggy": buggy}):
        for t in tickets:
            try:
                answers.append(handle(agent, t))
            except Exception as e:                              # keep going; the trace shows where it failed
                answers.append(f"FAILED {type(e).__name__}: {e}")
            print(f"{t['id']}: {answers[-1]}")
    return answers


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=["A", "B"], default="A")
    ap.add_argument("--buggy", action="store_true")
    a = ap.parse_args()
    run(a.config, a.buggy)
    from langchain_core.tracers.langchain import wait_for_all_tracers
    wait_for_all_tracers()                    # send every trace before the process ends
