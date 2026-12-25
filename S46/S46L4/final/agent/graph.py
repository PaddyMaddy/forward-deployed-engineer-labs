"""Cross-system agent (LangGraph): plan -> read tools -> follow-up reads -> human approval -> write -> answer.

Every write stops at an interrupt() until a person approves or rejects it; the run is checkpointed so it can resume
later. Every proposal, decision and write result goes to the hash-chained audit trail (agent/audit.py).

    ALLOW_WRITES=true python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
"""
from __future__ import annotations

import asyncio
import sys
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from . import audit, tracing

from .hub import Hub
from .planner import FakePlanner


class State(TypedDict, total=False):
    question: str
    steps: list[dict]
    observations: list[dict]
    proposed: dict | None
    write: dict | None
    answer: str
    trace_id: str


def build(hub: Hub, planner=None, checkpointer=None):
    planner = planner or FakePlanner()

    async def plan(s: State) -> State:
        with tracing.observe("generation", "plan", model=planner.name, input=s["question"]) as gen:
            steps = planner.plan(s["question"])
            gen.update(output=steps)
        refuse = next((x["refuse"] for x in steps if "refuse" in x), None)
        if refuse:
            return {"steps": [], "answer": refuse, "observations": [], "proposed": None}
        return {"steps": steps, "observations": [], "proposed": next((x["propose"] for x in steps if "propose" in x), None)}

    async def act(s: State) -> State:
        obs = list(s.get("observations", []))
        for step in [x for x in s["steps"] if "tool" in x]:
            obs.append({"tool": step["tool"], "args": step["args"], "result": await hub.call(step["tool"], step["args"])})
        more = planner.follow_up(s["question"], obs)
        for step in [x for x in more if "tool" in x]:
            obs.append({"tool": step["tool"], "args": step["args"], "result": await hub.call(step["tool"], step["args"])})
        proposed = s.get("proposed") or next((x["propose"] for x in more if "propose" in x), None)
        if proposed:
            audit.record("proposal", tool=proposed["tool"], args=proposed["args"], question=s["question"])
        return {"observations": obs, "proposed": proposed}

    async def write(s: State) -> State:
        p = s["proposed"]
        decision = interrupt({"tool": p["tool"], "args": p["args"], "question": s["question"]})      # pauses here
        audit.record("decision", tool=p["tool"], args=p["args"], approved=bool(decision.get("approved")), by=decision.get("by", "?"),
                     comment=decision.get("comment", ""))
        if not decision.get("approved"):
            return {"write": {"tool": p["tool"], "args": p["args"], "status": "rejected", "by": decision.get("by", "?")}}
        result = await hub.call(p["tool"], p["args"])
        audit.record("write", tool=p["tool"], args=p["args"], by=decision.get("by", "?"),
                     outcome="error" if isinstance(result, dict) and "error" in result else result.get("status", "done") if isinstance(result, dict) else "done",
                     result=result if isinstance(result, dict) else {"items": len(result)})
        return {"write": {"tool": p["tool"], "args": p["args"], "status": "done", "result": result}}

    async def answer(s: State) -> State:
        if s.get("answer"):
            return {}
        return {"answer": planner.answer(s["question"], s["observations"], s.get("write"))}

    g = StateGraph(State)
    for n, fn in [("plan", plan), ("act", act), ("write", write), ("answer", answer)]:
        g.add_node(n, fn)
    g.add_edge(START, "plan")
    g.add_conditional_edges("plan", lambda s: "answer" if s.get("answer") else "act")
    g.add_conditional_edges("act", lambda s: "write" if s.get("proposed") else "answer")
    g.add_edge("write", "answer")
    g.add_edge("answer", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


async def ask(question: str, decide=None, thread: str = "t1") -> State:
    """Run one question. `decide(pending) -> {"approved": bool, "by": name}` answers any approval request
    (no decide = reject, the safe default)."""
    from langgraph.types import Command
    async with Hub() as hub:
        graph = build(hub)
        cfg = {"configurable": {"thread_id": thread}}
        with tracing.observe("agent", "cross-system-agent", input={"question": question}, metadata={"thread": thread}) as root:
            state = await graph.ainvoke({"question": question}, cfg)
            while "__interrupt__" in state:
                pending = state["__interrupt__"][0].value
                with tracing.observe("guardrail", "human-approval", input=pending) as gate:
                    decision = decide(pending) if decide else {"approved": False, "by": "default (no approver)"}
                    gate.update(output=decision)
                state = await graph.ainvoke(Command(resume=decision), cfg)
            root.update(output=state.get("answer"))
            return {**state, "trace_id": tracing.trace_id()}


if __name__ == "__main__":
    s = asyncio.run(ask(" ".join(sys.argv[1:]) or "Is the scanner SN-ACME-0042 still under warranty?"))
    for o in s.get("observations", []):
        print(f"  tool {o['tool']}({', '.join(f'{k}={v}' for k, v in o['args'].items())})")
    if s.get("write"):
        print(f"  WRITE {s['write']['tool']} -> {s['write']['status']}")
    print(s["answer"])
