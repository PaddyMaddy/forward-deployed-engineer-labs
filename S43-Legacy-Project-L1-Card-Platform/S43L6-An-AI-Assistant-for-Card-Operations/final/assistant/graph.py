"""Card-operations assistant: a small LangGraph graph over the new interest service (read-only).

    python -m assistant.graph "Why was account 105 charged interest this month?"
route -> (lookup_interest | lookup_account | search_policy | refuse) -> answer
"""
from __future__ import annotations

import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from . import tools
from .llm import FakeLLM


class State(TypedDict, total=False):
    question: str
    intent: str
    acct_id: int | None
    facts: dict
    answer: str
    sources: list[str]


def build(llm=None, client=None):
    llm, client = llm or FakeLLM(), client or tools.api_client()

    def route(s: State) -> State:
        d = llm.route(s["question"])
        return {"intent": d["intent"], "acct_id": d["acct_id"]}

    def lookup_interest(s: State) -> State:
        p = tools.interest_preview(client, s["acct_id"])
        return {"facts": {"preview": p}, "sources": [f"GET /accounts/{s['acct_id']}/interest-preview", "docs/06-business-rules-INTCALC.md"]} if p \
            else {"intent": "not_found", "facts": {}, "sources": []}

    def lookup_account(s: State) -> State:
        a = tools.get_account(client, s["acct_id"])
        return {"facts": {"account": a}, "sources": [f"GET /accounts/{s['acct_id']}"]} if a else {"intent": "not_found", "facts": {}, "sources": []}

    def search_policy(s: State) -> State:
        hits = tools.search_docs(s["question"])
        return {"facts": {"passages": hits}, "sources": [h["source"] for h in hits[:2]]}

    def answer(s: State) -> State:
        if s["intent"] == "not_found":
            return {"answer": f"I could not find account {s['acct_id']}. Please check the number."}
        return {"answer": llm.write(s["intent"], s.get("facts", {}))}

    g = StateGraph(State)
    for name, fn in [("route", route), ("lookup_interest", lookup_interest), ("lookup_account", lookup_account),
                     ("search_policy", search_policy), ("answer", answer)]:
        g.add_node(name, fn)
    g.add_edge(START, "route")
    g.add_conditional_edges("route", lambda s: {"explain_interest": "lookup_interest", "account_summary": "lookup_account",
                                                "policy_question": "search_policy"}.get(s["intent"], "answer"))
    for n in ("lookup_interest", "lookup_account", "search_policy"):
        g.add_edge(n, "answer")
    g.add_edge("answer", END)
    return g.compile()


def ask(question: str, graph=None) -> dict:
    return (graph or build()).invoke({"question": question, "sources": []})


if __name__ == "__main__":
    r = ask(" ".join(sys.argv[1:]) or "Why was account 105 charged interest this month?")
    print(f"[{r['intent']}] {r['answer']}")
    for s in r.get("sources", []):
        print(f"  source: {s}")
