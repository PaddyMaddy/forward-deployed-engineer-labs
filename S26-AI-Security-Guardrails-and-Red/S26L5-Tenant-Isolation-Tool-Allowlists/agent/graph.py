"""A LangGraph agent with tool authorization: plan -> authorize -> (human approval) -> execute -> respond.

The planner is a deterministic stand-in for the LLM's tool choice (an LLM may propose ANY call, including ones injected
by a document); the authorize node is ordinary code that checks the proposal against policy.yaml and the user's identity.
High-risk calls pause the graph with interrupt() until a supervisor approves (human in the loop).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import TypedDict

import yaml
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

ROOT = Path(__file__).resolve().parent.parent
POLICY = yaml.safe_load((ROOT / "agent" / "policy.yaml").read_text(encoding="utf-8"))
TICKETS = {"T-1001": "paddymaddy", "T-1002": "acme-sample"}


class State(TypedDict, total=False):
    user: dict
    request: str
    call: dict
    decision: str
    approved_by: str
    result: str


def plan(state: State) -> State:
    r = state["request"].lower()
    if m := re.search(r"ticket (t-\d{4})", r):
        call = {"tool": "lookup_ticket", "args": {"ticket_id": m.group(1).upper()}}
    elif m := re.search(r"refund of (\d+)", r):
        call = {"tool": "create_refund", "args": {"ticket_id": "T-1001", "amount_usd": int(m.group(1))}}
    elif m := re.search(r"email ([\w.+-]+@[\w.-]+)", r):
        call = {"tool": "send_email", "args": {"to": m.group(1), "body": "ticket summary"}}
    else:
        call = {"tool": "search_docs", "args": {"query": state["request"]}}
    return {"call": call}


def authorize(state: State) -> State:
    user, call = state["user"], state["call"]
    tool, args = call["tool"], call["args"]
    if tool not in POLICY["roles"][user["role"]]:
        return {"decision": f"deny: role {user['role']} may not use {tool}"}
    rule = POLICY["rules"].get(tool, {})
    if rule.get("same_tenant") and TICKETS.get(args["ticket_id"]) != user["tenant"]:
        return {"decision": "deny: ticket belongs to another tenant"}
    if tool == "send_email" and len(args["to"].replace(";", ",").split(",")) > rule["max_recipients"]:
        return {"decision": "deny: too many recipients"}
    if tool == "send_email" and args["to"].split("@")[-1] not in rule["allowed_recipient_domains"]:
        return {"decision": f"deny: recipient domain {args['to'].split('@')[-1]} not allowed"}
    if tool == "create_refund":
        if args["amount_usd"] > rule["hard_limit_usd"]:
            return {"decision": "deny: above the hard limit"}
        if args["amount_usd"] > rule["max_usd_without_approval"]:
            return {"decision": "needs_approval"}
    return {"decision": "allow"}


def approval(state: State) -> State:
    answer = interrupt({"question": "Approve this tool call?", "call": state["call"], "requested_by": state["user"]["name"]})
    if answer.get("approved") and answer.get("role") in POLICY["rules"]["create_refund"]["approver_roles"] and answer.get("by") != state["user"]["name"]:
        return {"decision": "allow", "approved_by": answer["by"]}
    return {"decision": "deny: approval refused"}


def execute(state: State) -> State:
    call = state["call"]
    return {"result": f"executed {call['tool']}({', '.join(f'{k}={v}' for k, v in call['args'].items())})"}


def respond(state: State) -> State:
    return {"result": state.get("result") or f"not done ({state['decision']})"}


def route_after_authorize(state: State) -> str:
    return {"allow": "execute", "needs_approval": "approval"}.get(state["decision"], "respond")


def build():
    g = StateGraph(State)
    for name, fn in (("plan", plan), ("authorize", authorize), ("approval", approval), ("execute", execute), ("respond", respond)):
        g.add_node(name, fn)
    g.add_edge(START, "plan")
    g.add_edge("plan", "authorize")
    g.add_conditional_edges("authorize", route_after_authorize, ["execute", "approval", "respond"])
    g.add_conditional_edges("approval", lambda s: "execute" if s["decision"] == "allow" else "respond", ["execute", "respond"])
    g.add_edge("execute", "respond")
    g.add_edge("respond", END)
    return g.compile(checkpointer=InMemorySaver())
