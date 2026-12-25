"""Supervisor pattern in LangGraph: a supervisor decides which specialist works next (Command(goto=...)), each specialist
reports back, and the supervisor finishes with one combined answer. Compare with a single agent that has every tool."""
from __future__ import annotations

import json
import operator
import re
import sys
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from pydantic import BaseModel

from fake_llm import get_chat_model
from specialists import FINANCE, HR, IT

CALLS = {"llm": 0}


class Route(BaseModel):
    next: Literal["it_agent", "hr_agent", "finance_agent", "FINISH"]
    task: str = ""


class TeamState(TypedDict, total=False):
    request: str
    reports: Annotated[list[dict], operator.add]
    answer: str


SUPERVISOR = ("You supervise three specialists: it_agent (equipment, shipping), hr_agent (leave), finance_agent (budgets). "
              "Given the request and the reports so far, reply as JSON {next, task}: the next specialist and its sub-task, "
              "or next=FINISH when every part of the request is answered.")


def supervisor_rules(messages, tools):
    """Offline stand-in: split the request into the parts each specialist owns, in order, then finish."""
    data = json.loads(messages[-1].content)
    req, done = data["request"], {r["agent"] for r in data["reports"]}
    parts = [("it_agent", r"laptop|shipping|equipment|moving"), ("hr_agent", r"leave|carry"), ("finance_agent", r"budget|cost")]
    for agent, pattern in parts:
        if agent not in done and re.search(pattern, req, re.I):
            sentence = next((s for s in re.split(r"(?<=[.?:])\s+|, and |; ", req) if re.search(pattern, s, re.I)), req).strip()
            person = re.search(r"\b(Paddy|Maddy)\b", req)
            if person and person.group(1) not in sentence:          # a handoff must carry its context with it
                sentence = f"{sentence} (this is about {person.group(1)}; the request was: {req})"
            return json.dumps({"next": agent, "task": sentence})
    return json.dumps({"next": "FINISH"})


supervisor_llm = get_chat_model(supervisor_rules)
AGENTS = {"it_agent": IT, "hr_agent": HR, "finance_agent": FINANCE}


def supervisor(s: TeamState) -> Command[Literal["it_agent", "hr_agent", "finance_agent", "__end__"]]:
    CALLS["llm"] += 1
    out = supervisor_llm.invoke([SystemMessage(SUPERVISOR), HumanMessage(json.dumps({"request": s["request"], "reports": s.get("reports", [])}))])
    route = Route.model_validate_json(out.content)
    if route.next == "FINISH":
        answer = " ".join(r["result"] for r in s.get("reports", []))
        return Command(goto=END, update={"answer": answer})
    return Command(goto=route.next, update={"reports": [{"agent": route.next, "task": route.task, "result": "(working)"}]})


def run_specialist(name):
    def node(s: TeamState) -> Command[Literal["supervisor"]]:
        task = s["reports"][-1]["task"]
        res = AGENTS[name].invoke({"messages": [{"role": "user", "content": task}]})
        CALLS["llm"] += sum(1 for m in res["messages"] if m.type == "ai")
        # replace the "(working)" placeholder: append the finished report (the reducer keeps both; we read the last per agent)
        return Command(goto="supervisor", update={"reports": [{"agent": name, "task": task, "result": res["messages"][-1].content}]})
    return node


def build():
    g = StateGraph(TeamState)
    g.add_node("supervisor", supervisor)
    for name in AGENTS:
        g.add_node(name, run_specialist(name))
    g.add_edge(START, "supervisor")
    return g.compile()


def final_reports(state):
    latest = {}
    for r in state["reports"]:
        latest[r["agent"]] = r
    return [r for r in latest.values() if r["result"] != "(working)"]


if __name__ == "__main__":
    req = sys.argv[1] if len(sys.argv) > 1 else ("Paddy is moving to the Denver office next week: update the shipping address for his laptop, "
                                                 "and how many leave days can he carry over?")
    CALLS["llm"] = 0
    app = build()
    state = app.invoke({"request": req})
    print("REQUEST:", req)
    for r in final_reports(state):
        print(f"  {r['agent']:<13} task: {r['task']}\n  {'':<13} result: {r['result']}")
    print("ANSWER:", " ".join(r["result"] for r in final_reports(state)))
    print(f"LLM calls: {CALLS['llm']}")
