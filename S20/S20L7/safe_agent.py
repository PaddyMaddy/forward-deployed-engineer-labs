"""A safe tool-using agent in LangGraph: propose -> validate -> approve (human-in-the-loop for high-risk actions)
-> execute in a sandbox with a journal -> roll back everything if one step fails -> report."""
from __future__ import annotations

import re
from typing import TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from pydantic import ValidationError

import ops_tools as ops
from fake_llm import get_chat_model, tool_call

MAX_ACTIONS = 6
SYSTEM = "You are an IT operations agent. Propose the tool calls needed to complete the request. Do not explain."


class State(TypedDict, total=False):
    request: str
    proposed: list[dict]
    approved: list[dict]
    rejected: list[dict]
    results: list[str]
    status: str


def offline_rules(messages, tools):
    """Offline stand-in: proposes the standard offboarding runbook for the user named in the request."""
    user = re.search(r"offboard (\S+)", messages[-1].content, re.I).group(1).strip(".")
    calls = [tool_call("revoke_vpn", user=user), tool_call("disable_user", user=user), tool_call("archive_home", user=user),
             tool_call("run_script", script="export_audit.py"), tool_call("delete_user", user=user)]
    if "--typo" in messages[-1].content:                                  # a malformed call, as models sometimes make
        calls.insert(0, tool_call("disable_user", user="Contractor Sample!"))
    return AIMessage("", tool_calls=calls)


def build(model=None, checkpointer=None):
    llm = (model or get_chat_model(offline_rules)).bind_tools(ops.tool_specs())

    def propose(s: State):
        msg = llm.invoke([SystemMessage(SYSTEM), HumanMessage(s["request"])])
        return {"proposed": [{"name": c["name"], "args": c["args"]} for c in msg.tool_calls]}

    def validate(s: State):
        ok, bad = [], []
        for c in s["proposed"]:
            reason = None
            if c["name"] not in ops.SCHEMAS:
                reason = "unknown tool"
            else:
                try:
                    args = ops.SCHEMAS[c["name"]](**c["args"]).model_dump()
                except ValidationError as e:
                    reason = "invalid arguments: " + e.errors()[0]["msg"]
                else:
                    if args.get("user") in ops.PROTECTED:
                        reason = f"{args['user']} is a protected account"
            if reason is None and len(ok) >= MAX_ACTIONS:
                reason = f"more than {MAX_ACTIONS} actions in one run"
            (bad if reason else ok).append({**c, **({"reason": reason} if reason else {"risk": ops.RISK[c["name"]]})})
        return {"approved": ok, "rejected": bad}

    def approve(s: State):
        high = [c for c in s["approved"] if c["risk"] == "high"]
        if not high:
            return {}
        decision = interrupt({"question": "Approve these high-risk actions?", "actions": high})   # pauses here
        if decision.get("approve"):
            return {}
        return {"approved": [c for c in s["approved"] if c["risk"] != "high"],
                "rejected": s["rejected"] + [{**c, "reason": f"denied by {decision.get('by', 'approver')}"} for c in high]}

    def execute(s: State):
        journal, results = [], []
        for c in s["approved"]:
            try:
                out = ops.ACTIONS[c["name"]](**c["args"])
            except Exception as e:
                results.append(f"FAILED {c['name']}({c['args']}): {type(e).__name__}: {e}")
                for name, args in reversed(journal):                      # compensate in reverse order
                    results.append("ROLLBACK " + ops.ACTIONS[name](**args)["done"])
                return {"results": results, "status": "rolled back"}
            results.append(f"OK {c['name']}: {out['done']}")
            if out.get("undo"):
                journal.append(out["undo"])
        return {"results": results, "status": "done"}

    g = StateGraph(State)
    for name, fn in [("propose", propose), ("validate", validate), ("approve", approve), ("execute", execute)]:
        g.add_node(name, fn)
    g.add_edge(START, "propose")
    g.add_edge("propose", "validate")
    g.add_edge("validate", "approve")
    g.add_edge("approve", "execute")
    g.add_edge("execute", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())
