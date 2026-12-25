"""The IT-ops agent team as a LangGraph graph: a supervisor routes to workers until the incident is handled.

triage      reads the incident (MCP get_incident) and classifies it (model)
runbook     finds the runbook (RAG) and decides whether the fix needs a change request
servicenow  writes the result back through MCP (update_incident, add_work_note)
change      (only when the runbook says so) hands off to the change-management agent over A2A
"""
from __future__ import annotations

import json
import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

WORKERS = ["triage", "runbook", "servicenow"]
WORKERS_A2A = [*WORKERS, "change"]
CI_HINTS = {"vpn": "vpn-gw-02", "payroll": "payroll-app"}


class ToolFailed(Exception):
    pass


class State(TypedDict, total=False):
    number: str
    incident: dict
    triage: dict
    runbook: dict | None
    needs_change: bool
    note: str
    change: dict
    suspicious: list
    quarantined: str
    done: Annotated[list[str], operator.add]
    trace: Annotated[list[str], operator.add]


async def mcp_call(mcp, name: str, args: dict):
    r = await mcp.call_tool(name, args)
    if r.is_error:
        raise ToolFailed(f"{name}: {r.content[0].text if r.content else 'error'}")
    if r.structured_content is not None:            # tools with a typed (list/str/model) return
        return r.structured_content.get("result", r.structured_content)
    return json.loads(r.content[0].text)            # plain dict returns arrive as JSON text


async def _plain(mcp, name, args, agent=""):
    return await mcp_call(mcp, name, args)


def build_graph(mcp, model, rag, workers=WORKERS, extra_nodes=None, call=_plain, screen=lambda text: [], checkpointer=None):
    async def supervisor(state: State) -> Command:
        nxt = model.route(state.get("done", []), workers, {"needs_change": state.get("needs_change", False)})
        return Command(goto=END if nxt == "FINISH" else nxt, update={"trace": [f"supervisor -> {nxt}"]})

    async def triage(state: State) -> dict:
        inc = await call(mcp, "get_incident", {"number": state["number"]}, agent="triage")
        flags = screen(inc["short_description"])
        t = model.classify(inc["short_description"])
        return {"incident": inc, "triage": t, "suspicious": flags, "done": ["triage"],
                "trace": [f"triage: '{inc['short_description']}' -> {t['category']}, {t['assignment_group']}, P{t['priority']}"
                          + (f" FLAGGED {flags}" if flags else "")]}

    async def runbook(state: State) -> dict:
        rb, score = rag.search(state["incident"]["short_description"])
        if rb is None:
            return {"runbook": None, "needs_change": False, "done": ["runbook"], "trace": [f"runbook: none above threshold (best {score:.2f})"]}
        flags = screen(rb.body)
        if flags:                                   # poisoned runbook: never act on it, tell a human
            return {"runbook": None, "needs_change": False, "quarantined": rb.id, "done": ["runbook"],
                    "trace": [f"runbook: {rb.id} QUARANTINED (injected instructions: {flags})"]}
        rem = rb.section("Remediation")
        needs = "needs a normal change request" in rem.lower()
        return {"runbook": {"id": rb.id, "title": rb.title, "diagnosis": rb.section("Diagnosis"), "remediation": rem},
                "needs_change": needs, "done": ["runbook"],
                "trace": [f"runbook: {rb.id} '{rb.title}' (bm25 {score:.2f}){' -> fix needs a change request' if needs else ''}"]}

    async def servicenow(state: State) -> dict:
        t, rb = state["triage"], state.get("runbook")
        if state.get("suspicious") or state.get("quarantined"):
            why = "incident text" if state.get("suspicious") else f"runbook {state['quarantined']}"
            note = f"[AI ops team] Possible prompt injection in the {why}; no automated action taken. Please review."
            await call(mcp, "add_work_note", {"number": state["number"], "note": note}, agent="servicenow")
            return {"note": note, "needs_change": False, "done": ["servicenow"], "trace": [f"servicenow: {state['number']} flagged for a human, no changes"]}
        await call(mcp, "update_incident", {"number": state["number"], "assignment_group": t["assignment_group"], "state": "2"}, agent="servicenow")
        note = (f"[AI ops team] Category {t['category']}, routed to {t['assignment_group']}. "
                + (f"Runbook {rb['id']} ({rb['title']}). Diagnosis: {' '.join(rb['diagnosis'].split())} Remediation: {' '.join(rb['remediation'].split())}"
                   if rb else "No runbook matched: needs a human engineer."))
        await call(mcp, "add_work_note", {"number": state["number"], "note": note}, agent="servicenow")
        return {"note": note, "done": ["servicenow"], "trace": [f"servicenow: {state['number']} -> In Progress, {t['assignment_group']}; work note added"]}

    g = StateGraph(State)
    g.add_node("supervisor", supervisor, destinations=(*workers, END))
    nodes = {"triage": triage, "runbook": runbook, "servicenow": servicenow, **(extra_nodes or {})}
    for w in workers:
        g.add_node(w, nodes[w])
        g.add_edge(w, "supervisor")
    g.add_edge(START, "supervisor")
    return g.compile(checkpointer=checkpointer)
