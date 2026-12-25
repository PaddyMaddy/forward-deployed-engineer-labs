"""Cross-system agent (LangGraph): plan -> read tools -> follow-up reads -> optional write -> answer.

    ALLOW_WRITES=true python -m agent.graph "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
"""
from __future__ import annotations

import asyncio
import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from .hub import Hub
from .planner import FakePlanner


class State(TypedDict, total=False):
    question: str
    steps: list[dict]
    observations: list[dict]
    proposed: dict | None
    write: dict | None
    answer: str


def build(hub: Hub, planner=None):
    planner = planner or FakePlanner()

    async def plan(s: State) -> State:
        steps = planner.plan(s["question"])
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
        return {"observations": obs, "proposed": proposed}

    async def write(s: State) -> State:
        p = s["proposed"]
        result = await hub.call(p["tool"], p["args"])
        status = "failed" if isinstance(result, dict) and "error" in result else "done"
        return {"write": {"tool": p["tool"], "args": p["args"], "status": status, "result": result}}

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
    return g.compile()


async def ask(question: str) -> State:
    async with Hub() as hub:
        return await build(hub).ainvoke({"question": question})


if __name__ == "__main__":
    s = asyncio.run(ask(" ".join(sys.argv[1:]) or "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"))
    for o in s.get("observations", []):
        print(f"  tool {o['tool']}({', '.join(f'{k}={v}' for k, v in o['args'].items())})")
    if s.get("write"):
        print(f"  WRITE {s['write']['tool']} -> {s['write']['status']}")
    print(s["answer"])
