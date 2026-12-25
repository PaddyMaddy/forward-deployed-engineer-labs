"""Graph RAG: questions about relationships (who is on call, what breaks, who owns) are answered by walking a graph,
with vector search used only to find the entry node. The agent (create_agent from LangChain 1.x) picks the tool."""
from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore

from embeddings import HashingEmbeddings
from fake_llm import get_chat_model, tool_call
from graph_store import get_graph
from kb import load_kb

HERE = Path(__file__).parent
graph = get_graph()
store = InMemoryVectorStore.from_documents(load_kb(HERE / "data" / "kb"), HashingEmbeddings())
SYSTEMS = ["PaddyMaddy Connect VPN", "Finance Portal", "HR Portal", "ServiceNow"]


@tool
def who_is_on_call(topic: str) -> str:
    """Find who is on call for the system behind a policy topic (for example 'expense claims')."""
    doc = store.similarity_search(topic, k=1)[0]                 # vector search finds the entry node ...
    rows = graph.on_call_for_policy(doc.metadata["doc_id"])       # ... the graph does the multi-hop part
    return json.dumps({"matched_policy": doc.metadata["doc_id"], "rows": rows})


@tool
def affected_if_down(system: str) -> str:
    """List the systems that stop working, directly or indirectly, when the given system is down."""
    name = difflib.get_close_matches(system, SYSTEMS, n=1, cutoff=0.1) or [system]
    return json.dumps({"system": name[0], "rows": graph.dependents_of(name[0])})


@tool
def policies_owned_by(person: str) -> str:
    """List the policies a person owns."""
    return json.dumps({"person": person, "rows": graph.policies_owned_by(person)})


TOOLS = [who_is_on_call, affected_if_down, policies_owned_by]
SYSTEM_PROMPT = ("You answer questions about PaddyMaddy's people, teams, systems and policies. Always call exactly one tool, "
                 "then answer in one sentence using only the tool result, naming the path you followed.")


def offline_rules(messages, tools):
    last = messages[-1]
    if isinstance(last, ToolMessage):                       # second turn: turn the rows into a sentence
        data = json.loads(last.content)
        rows = data["rows"]
        if not rows:
            return "The graph has no answer for that."
        if "on_call" in rows[0]:
            r = rows[0]
            return f"{r['on_call']} is on call: {r['policy']} governs {r['system']}, which the {r['team']} team owns."
        if "affected" in rows[0]:
            return f"If {data['system']} is down, these systems are affected: " + ", ".join(r["affected"] for r in rows) + "."
        return f"{data['person']} owns " + ", ".join(f"{r['policy']} ({r['title']})" for r in rows) + "."
    q = last.content
    if re.search(r"on call|contact|who do i call", q, re.I):
        return AIMessage("", tool_calls=[tool_call("who_is_on_call", topic=q)])
    if re.search(r"down|break|affected|outage", q, re.I):
        sys_name = next((s for s in SYSTEMS if any(w.lower() in q.lower() for w in s.split() if len(w) >= 3)), q)
        return AIMessage("", tool_calls=[tool_call("affected_if_down", system=sys_name)])
    person = next((w for w in re.findall(r"\b[A-Z][a-z]+\b", q) if w in ("Paddy", "Maddy")), "")
    return AIMessage("", tool_calls=[tool_call("policies_owned_by", person=person)])


def build_agent():
    return create_agent(get_chat_model(offline_rules), TOOLS, system_prompt=SYSTEM_PROMPT)


if __name__ == "__main__":
    agent = build_agent()
    for q in sys.argv[1:] or ["Who is on call for the system where I submit expense claims?",
                              "Which systems are affected if the VPN is down?", "Which policies does Paddy own?"]:
        out = agent.invoke({"messages": [{"role": "user", "content": q}]})
        call = next(m for m in out["messages"] if isinstance(m, AIMessage) and m.tool_calls).tool_calls[0]
        print("Q:", q)
        print("   tool:", call["name"], call["args"])
        print("   graph:", out["messages"][-2].content)
        print("A:", out["messages"][-1].content, "\n")
