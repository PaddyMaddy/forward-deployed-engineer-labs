"""Corrective RAG (CRAG) as a LangGraph workflow:
retrieve -> evaluate -> (correct: refine) | (incorrect: rewrite + web search) | (ambiguous: both) -> generate."""
from __future__ import annotations

import operator
import re
import sys
from pathlib import Path
from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.vectorstores import InMemoryVectorStore
from langgraph.graph import END, START, StateGraph

from embeddings import HashingEmbeddings
from evaluator import RetrievalEvaluator
from fake_llm import get_chat_model
from kb import load_kb
from web_search import get_search

HERE = Path(__file__).parent
KEEP = 0.2                     # a chunk must score at least this to reach the prompt ("knowledge refinement")


class CragState(TypedDict, total=False):
    question: str
    docs: list[dict]            # {"id", "text", "score"}
    action: str                 # correct | incorrect | ambiguous
    web_query: str
    context: list[dict]
    answer: str
    trace: Annotated[list[str], operator.add]


# ---- the offline stand-in model (a real LLM gets the same system prompts) ----
def offline_rules(messages, tools):
    system, user = messages[0].content, messages[-1].content
    if system.startswith("Rewrite"):
        words = re.findall(r"[A-Za-z0-9]+", user.split("Question:", 1)[-1])
        return " ".join(w for w in words if w.lower() not in {"what", "which", "does", "do", "the", "is", "a", "i", "use", "my", "on"})
    # answer: quote the best-scored context line, cite it, or abstain
    ctx = re.findall(r"\[(.+?)\] (.+)", user)
    return f"{ctx[0][1]} [{ctx[0][0]}]" if ctx else "I don't know: nothing in the knowledge base or on the web answers this."


REWRITE = "Rewrite the question as a short web search query. Return only the query."
ANSWER = ("Answer the question using ONLY the context lines. Cite the id in square brackets after each fact. "
          "If the context does not answer the question, say you don't know.")


def build_crag(store: InMemoryVectorStore | None = None, evaluator: RetrievalEvaluator | None = None, search=None, llm=None):
    store = store or InMemoryVectorStore.from_documents(load_kb(HERE / "data" / "kb"), HashingEmbeddings())
    evaluator, search = evaluator or RetrievalEvaluator(), search or get_search()
    llm = llm or get_chat_model(offline_rules)

    def retrieve(s: CragState):
        hits = store.similarity_search(s["question"], k=6)
        return {"docs": [{"id": d.id, "text": d.page_content} for d in hits], "trace": [f"retrieve: {len(hits)} chunks"]}

    def evaluate(s: CragState):
        scores = evaluator.scores(s["question"], [d["text"] for d in s["docs"]])
        docs = [dict(d, score=round(sc, 3)) for d, sc in zip(s["docs"], scores)]
        best = max(scores, default=0.0)
        action = evaluator.action(best)
        return {"docs": docs, "action": action, "trace": [f"evaluate: best score {best:.3f} -> {action.upper()}"]}

    def refine(s: CragState):
        kept = sorted((d for d in s["docs"] if d["score"] >= KEEP), key=lambda d: d["score"], reverse=True)
        return {"context": kept, "trace": [f"refine: kept {len(kept)} of {len(s['docs'])} chunks"]}

    def rewrite(s: CragState):
        q = llm.invoke([SystemMessage(REWRITE), HumanMessage(f"Question: {s['question']}")]).content.strip()
        return {"web_query": q, "trace": [f"rewrite for web: {q!r}"]}

    def web(s: CragState):
        pages = search.search(s["web_query"])
        scores = evaluator.scores(s["question"], [p["content"] for p in pages])
        found = [{"id": p["url"], "text": p["content"], "score": round(sc, 3)} for p, sc in zip(pages, scores) if sc >= KEEP]
        return {"context": s.get("context", []) + found, "trace": [f"web search: {len(pages)} pages, {len(found)} relevant"]}

    def generate(s: CragState):
        lines = "\n".join(f"[{c['id']}] {c['text']}" for c in sorted(s.get("context", []), key=lambda c: -c["score"]))
        ans = llm.invoke([SystemMessage(ANSWER), HumanMessage(f"Context:\n{lines}\n\nQuestion: {s['question']}")]).content
        return {"answer": ans, "trace": ["generate"]}

    def route(s: CragState) -> str:
        return {"correct": "refine", "incorrect": "rewrite", "ambiguous": "refine_then_web"}[s["action"]]

    g = StateGraph(CragState)
    for name, fn in [("retrieve", retrieve), ("evaluate", evaluate), ("refine", refine), ("refine_then_web", refine),
                     ("rewrite", rewrite), ("web_search", web), ("generate", generate)]:
        g.add_node(name, fn)
    g.add_edge(START, "retrieve")
    g.add_edge("retrieve", "evaluate")
    g.add_conditional_edges("evaluate", route, ["refine", "rewrite", "refine_then_web"])
    g.add_edge("refine", "generate")
    g.add_edge("refine_then_web", "rewrite")
    g.add_edge("rewrite", "web_search")
    g.add_edge("web_search", "generate")
    g.add_edge("generate", END)
    return g.compile()


if __name__ == "__main__":
    app = build_crag()
    if "--mermaid" in sys.argv:
        print(app.get_graph().draw_mermaid())
        sys.exit()
    for q in sys.argv[1:] or ["How many days of annual leave do I get?", "When is the planned maintenance window of the finance portal?",
                              "What is the capital of Australia?"]:
        out = app.invoke({"question": q})
        print("Q:", q)
        for t in out["trace"]:
            print("   ", t)
        print("A:", out["answer"], "\n")
