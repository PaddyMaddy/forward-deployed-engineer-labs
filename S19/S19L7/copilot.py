"""The Enterprise Knowledge Copilot as a LangGraph workflow:
route -> (docs: hybrid retrieve -> rerank + relevance gate -> cited answer | abstain) or (graph: relationship answer)."""
from __future__ import annotations

import operator
import re
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from answer import ABSTAIN, build_prompt, check_citations, offline_rules
from embeddings import HashingEmbeddings
from fake_llm import get_chat_model
from graph_store import get_graph
from hybrid import BM25, rrf
from indexer import sync
from relevance import MIN_RELEVANCE, RelevanceGate
from store import get_store

HERE = Path(__file__).parent


class CopilotState(TypedDict, total=False):
    question: str
    groups: list[str]
    route: Literal["docs", "graph"]
    candidates: list
    answer: str
    citations: list[dict]
    abstained: bool
    trace: Annotated[list[str], operator.add]


class Copilot:
    def __init__(self, kb_dir: Path = HERE / "data" / "kb", window: bool = True):
        self.window = window
        self.emb, self.store, self.bm25 = HashingEmbeddings(), get_store(), BM25()
        self.gate, self.graph, self.llm = RelevanceGate(), get_graph(), get_chat_model(offline_rules)
        self.kb_dir = kb_dir
        self.reindex()
        self.app = self._build()

    def reindex(self) -> dict:
        diff = sync(self.store, self.kb_dir, self.emb)
        self.bm25.index(self.store.rows.values() if hasattr(self.store, "rows") else [])
        return diff

    # ---------- nodes ----------
    def route(self, s: CopilotState):
        graph_q = re.search(r"\b(on call|who owns|owns|affected|depends|down)\b", s["question"], re.I)
        r = "graph" if graph_q else "docs"
        return {"route": r, "trace": [f"route: {r}"]}

    def retrieve(self, s: CopilotState):
        vec = self.store.search(self.emb.embed_query(s["question"]), k=8, groups=s["groups"])
        kw = self.bm25.search(s["question"], k=8, groups=s["groups"])
        fused = rrf(vec, kw)[:8]
        return {"candidates": fused, "trace": [f"hybrid retrieve: {len(vec)} vector + {len(kw)} keyword -> {len(fused)} fused"]}

    def rerank(self, s: CopilotState):
        scores = self.gate.scores(s["question"], [c.text for c in s["candidates"]])
        ranked = sorted(zip(s["candidates"], scores), key=lambda x: -x[1])
        kept = [(c, round(sc, 3)) for c, sc in ranked if sc >= MIN_RELEVANCE][:3]
        trace = [f"rerank + gate: {len(kept)} chunk(s) >= {MIN_RELEVANCE}"]
        if self.window and kept:
            kept = [(self.with_next(c), sc) for c, sc in kept]
            trace.append("window: each chunk + the next line of the same document")
        return {"candidates": kept, "trace": trace}

    def with_next(self, c):
        """Small-to-big: rank small chunks, but give the model the chunk plus its neighbour, because an instruction
        often continues on the next line ("error 809 ..." / "Switch to the TLS fallback profile ...")."""
        doc, n = c.id.split("#")
        nxt = getattr(self.store, "rows", {}).get(f"{doc}#{int(n) + 1}")
        if not nxt:
            return c
        return type(c)(c.id, c.text + " " + nxt.text, c.meta, c.vector)

    def answer(self, s: CopilotState):
        if not s["candidates"]:
            return {"answer": ABSTAIN, "abstained": True, "citations": [], "trace": ["abstain: nothing relevant"]}
        sources = [{"text": c.text, **c.meta} for c, _ in s["candidates"]]
        text, cited = check_citations(self.llm.invoke(build_prompt(s["question"], sources)).content, len(sources))
        if not cited:
            return {"answer": ABSTAIN, "abstained": True, "citations": [], "trace": ["abstain: no valid citation"]}
        cits = [{"n": n, "chunk_id": s["candidates"][n - 1][0].id, "doc_id": sources[n - 1]["doc_id"], "title": sources[n - 1]["title"],
                 "updated": sources[n - 1]["updated"], "relevance": s["candidates"][n - 1][1]} for n in cited]
        return {"answer": text, "abstained": False, "citations": cits, "trace": [f"answer with {len(cits)} citation(s)"]}

    def graph_answer(self, s: CopilotState):
        q = s["question"]
        if re.search(r"on call", q, re.I):
            hits = self.store.search(self.emb.embed_query(q), k=1, groups=s["groups"])   # entry node respects permissions
            rows = self.graph.on_call_for_policy(hits[0][0].meta["doc_id"]) if hits else []
            if rows:
                r = rows[0]
                return {"answer": f"{r['on_call']} is on call for {r['system']} ({r['team']} team). [graph: {r['policy']} GOVERNS {r['system']} <- OWNS {r['team']} <- ON_CALL_FOR {r['on_call']}]",
                        "abstained": False, "citations": [{"n": 1, "doc_id": r["policy"], "path": f"{r['policy']}->{r['system']}->{r['team']}->{r['on_call']}"}],
                        "trace": ["graph: on_call_for_policy"]}
        if re.search(r"down|affected|depends", q, re.I):
            system = next((n for n in ("PaddyMaddy Connect VPN", "Finance Portal", "HR Portal", "ServiceNow")
                           if any(w.lower() in q.lower() for w in n.split() if len(w) >= 3)), None)
            rows = self.graph.dependents_of(system) if system else []
            if rows:
                names = ", ".join(r["affected"] for r in rows)
                return {"answer": f"If {system} is down, these systems are affected: {names}. [graph: DEPENDS_ON]",
                        "abstained": False, "citations": [{"n": 1, "doc_id": system, "path": "DEPENDS_ON*1..3"}], "trace": ["graph: dependents_of"]}
        return {"answer": ABSTAIN, "abstained": True, "citations": [], "trace": ["graph: no matching relationship"]}

    def _build(self):
        g = StateGraph(CopilotState)
        for name in ("route", "retrieve", "rerank", "answer", "graph_answer"):
            g.add_node(name, getattr(self, name))
        g.add_edge(START, "route")
        g.add_conditional_edges("route", lambda s: s["route"], {"docs": "retrieve", "graph": "graph_answer"})
        g.add_edge("retrieve", "rerank")
        g.add_edge("rerank", "answer")
        g.add_edge("answer", END)
        g.add_edge("graph_answer", END)
        return g.compile()

    def ask(self, question: str, groups: list[str]) -> dict:
        out = self.app.invoke({"question": question, "groups": groups})
        return {k: out.get(k) for k in ("answer", "abstained", "citations", "trace", "route")}
