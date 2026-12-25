"""A support-ticket workflow in LangGraph: classify -> route to a specialist node -> draft reply,
with persistent checkpoints in SQLite so a run survives a crash and can be inspected, resumed and replayed."""
from __future__ import annotations

import json
import operator
import os
import re
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy
from pydantic import BaseModel

from fake_llm import get_chat_model


class Classification(BaseModel):
    category: Literal["billing", "technical", "access", "other"]
    priority: Literal["P1", "P2", "P3", "P4"]


class TicketState(TypedDict, total=False):
    id: str
    customer: str
    text: str
    category: str
    priority: str
    findings: str
    reply: str
    steps: Annotated[list[str], operator.add]          # reducer: every node appends, nothing is overwritten


def offline_rules(messages, tools):
    """Offline stand-in for the classifier and the reply writer."""
    system, user = messages[0].content, messages[-1].content
    if system.startswith("Classify"):
        t = user.lower()
        cat = "billing" if re.search(r"charge|invoice|refund", t) else "technical" if re.search(r"error|api|down|503", t) \
            else "access" if re.search(r"sign in|mfa|password|login", t) else "other"
        cat = "technical" if re.search(r"error \d{3}|503|500", t) else cat
        prio = "P1" if "production is down" in t else "P3" if cat != "other" else "P4"
        return json.dumps({"category": cat, "priority": prio})
    data = json.loads(user)
    return (f"Hello {data['customer']}, thank you for reporting this. {data['findings']} "
            f"Your ticket {data['id']} has priority {data['priority']}. - PaddyMaddy Support")


llm = get_chat_model(offline_rules)
FLAKY = {"fail_times": int(os.getenv("FLAKY_FAILS", "0"))}      # demo switch: make the status API fail N times


def classify(s: TicketState):
    out = llm.invoke([SystemMessage("Classify the ticket. Reply as JSON with category and priority."), HumanMessage(s["text"])])
    c = Classification.model_validate_json(out.content)
    return {"category": c.category, "priority": c.priority, "steps": [f"classify: {c.category}/{c.priority}"]}


def route(s: TicketState) -> str:
    if s["priority"] == "P1":
        return "escalate"
    return {"billing": "billing", "technical": "technical", "access": "access"}.get(s["category"], "general")


def billing(s: TicketState):
    inv = re.search(r"PM-INV-\d+", s["text"])
    return {"findings": f"Billing found a duplicate charge on {inv.group(0) if inv else 'your invoice'}; a refund is queued.", "steps": ["billing"]}


def technical(s: TicketState):
    if FLAKY["fail_times"] > 0:                                 # an unreliable dependency
        FLAKY["fail_times"] -= 1
        print("    technical: status API timed out", flush=True)
        raise ConnectionError("status API timed out")
    return {"findings": "Engineering reproduced the error and is working on a fix; we will update you within 4 hours.", "steps": ["technical"]}


def access(s: TicketState):
    return {"findings": "We reset MFA for the user; ask them to sign in again and register the authenticator app.", "steps": ["access"]}


def escalate(s: TicketState):
    return {"findings": "This is a production outage: the on-call engineer has been paged and will call you within 15 minutes.",
            "steps": ["escalate: paged on-call"]}


def general(s: TicketState):
    return {"findings": "We have passed your request to the right team.", "steps": ["general"]}


def draft_reply(s: TicketState):
    payload = json.dumps({k: s[k] for k in ("id", "customer", "priority", "findings")})
    return {"reply": llm.invoke([SystemMessage("Write a short, polite reply."), HumanMessage(payload)]).content, "steps": ["draft_reply"]}


TRANSIENT = RetryPolicy(max_attempts=3, initial_interval=0.1, retry_on=ConnectionError)


def build(checkpointer=None, technical_retry: RetryPolicy | None = TRANSIENT):
    g = StateGraph(TicketState)
    g.add_node("classify", classify)
    for name, fn in [("billing", billing), ("access", access), ("escalate", escalate), ("general", general)]:
        g.add_node(name, fn)
    g.add_node("technical", technical, retry_policy=technical_retry)
    g.add_node("draft_reply", draft_reply)
    g.add_edge(START, "classify")
    g.add_conditional_edges("classify", route, ["billing", "technical", "access", "escalate", "general"])
    for n in ("billing", "technical", "access", "escalate", "general"):
        g.add_edge(n, "draft_reply")
    g.add_edge("draft_reply", END)
    return g.compile(checkpointer=checkpointer)
