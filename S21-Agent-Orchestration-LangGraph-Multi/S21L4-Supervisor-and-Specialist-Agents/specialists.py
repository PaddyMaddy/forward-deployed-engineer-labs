"""Three specialist agents, each with only its own tools (least privilege). Built with LangChain create_agent."""
from __future__ import annotations

import json
import re

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool

from fake_llm import get_chat_model, tool_call

STATE = {"shipping": {"paddy": "Austin office"}, "leave_balance": {"paddy": 13, "maddy": 6}, "budget_left": {"it": 182000}}


# ---------- IT tools ----------
@tool
def update_shipping_address(user: str, office: str) -> str:
    """Change the office where a user's IT equipment is shipped."""
    old = STATE["shipping"].get(user)
    STATE["shipping"][user] = office
    return f"shipping address of {user}: {old} -> {office}"


# ---------- HR tools ----------
@tool
def leave_balance(user: str) -> str:
    """Unused annual leave days of a user this year."""
    return json.dumps({"user": user, "unused_days": STATE["leave_balance"][user], "carry_over_max": 10})


# ---------- Finance tools ----------
@tool
def budget_left(cost_center: str) -> str:
    """Remaining budget of a cost center in USD."""
    return json.dumps({"cost_center": cost_center, "left_usd": STATE["budget_left"][cost_center]})


def specialist_rules(messages, tools):
    """Offline stand-in for each specialist: call its one tool, then summarize the result in one sentence."""
    task = next(m.content for m in reversed(messages) if isinstance(m, HumanMessage))
    last = messages[-1]
    if isinstance(last, ToolMessage):
        if last.name == "leave_balance":
            d = json.loads(last.content)
            return f"{d['user'].title()} has {d['unused_days']} unused days; up to {d['carry_over_max']} carry over, so {min(d['unused_days'], d['carry_over_max'])} days move to next year."
        if last.name == "budget_left":
            d = json.loads(last.content)
            return f"The {d['cost_center'].upper()} cost center has USD {d['left_usd']:,} left."
        return f"Done: {last.content}."
    name = tools[0]["function"]["name"]
    user = (re.search(r"\b(paddy|maddy)\b", task, re.I) or re.search(r"(\w+)", task)).group(1).lower()
    if name == "update_shipping_address":
        office = re.search(r"to the (\w+) office", task).group(1) + " office"
        return AIMessage("", tool_calls=[tool_call(name, user=user, office=office)])
    if name == "leave_balance":
        return AIMessage("", tool_calls=[tool_call(name, user=user)])
    return AIMessage("", tool_calls=[tool_call(name, cost_center="it")])


def make(name: str, tools, prompt: str, model=None):
    return create_agent(model or get_chat_model(specialist_rules), tools, system_prompt=prompt, name=name)


IT = make("it_agent", [update_shipping_address], "You are the IT specialist. Use only your tools.")
HR = make("hr_agent", [leave_balance], "You are the HR specialist. Use only your tools.")
FINANCE = make("finance_agent", [budget_left], "You are the finance specialist. Use only your tools.")
