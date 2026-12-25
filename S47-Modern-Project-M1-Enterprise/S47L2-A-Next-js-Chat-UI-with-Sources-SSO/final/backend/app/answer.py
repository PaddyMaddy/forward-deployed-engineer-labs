"""Grounded answering with citations and abstention. The LLM is injectable (fake in the lab, a real model in production)."""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Protocol

import httpx

from .embeddings import tokens
from .models import Answer, Citation, Hit

PROMPT = (Path(__file__).resolve().parents[2] / "prompts" / "answer_system.txt").read_text(encoding="utf-8")
NOT_IN_DOCS = "I can't find this in the documents you have access to."


class LLM(Protocol):
    def complete(self, system: str, user: str) -> str: ...


def build_user_prompt(question: str, hits: list[Hit]) -> str:
    blocks = [f"[{i}] ({h.chunk.doc_id} | {h.chunk.title} | {h.chunk.heading})\n{h.chunk.text}" for i, h in enumerate(hits, 1)]
    return "SOURCES\n" + "\n\n".join(blocks) + f"\n\nQUESTION\n{question}"


class ExtractiveFakeLLM:
    """Deterministic offline model for the lab: picks the source sentences that best match the question and cites
    them, or answers NOT_FOUND. It follows the same prompt contract as a real model, so the Answerer is unchanged."""

    def complete(self, system: str, user: str) -> str:
        src_part, _, question = user.partition("\n\nQUESTION\n")
        q = set(tokens(question))
        need = 2 if len(q) >= 3 else 1
        scored = []
        for m in re.finditer(r"\[(\d+)\] [^\n]*\n(.*?)(?=\n\n\[\d+\] |\Z)", src_part, re.S):
            for s in re.split(r"(?<=[.!?])\s+", m.group(2).strip()):
                overlap = len(q & set(tokens(s)))
                if overlap >= need:
                    scored.append((overlap, -int(m.group(1)), s.strip(), m.group(1)))
        if not scored:
            return "NOT_FOUND"
        best = sorted(scored, reverse=True)[:2]
        return " ".join(f"{s.rstrip('.')}. [{n}]" for _, _, s, n in best)


class OpenAIChatLLM:
    """Production model (needs OPENAI_API_KEY). Model name from LLM_MODEL."""

    def __init__(self, model: str | None = None):
        self.model = model or os.getenv("LLM_MODEL", "gpt-5-mini")

    def complete(self, system: str, user: str) -> str:
        r = httpx.post("https://api.openai.com/v1/chat/completions", timeout=60,
                       headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                       json={"model": self.model, "messages": [{"role": "system", "content": system},
                                                               {"role": "user", "content": user}]})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


class Answerer:
    def __init__(self, llm: LLM, min_similarity: float = 0.20):
        self.llm, self.min_similarity = llm, min_similarity

    def answer(self, question: str, hits: list[Hit]) -> Answer:
        if not hits:
            return Answer(answer=NOT_IN_DOCS, abstained=True, reason="no_documents")
        if max(h.similarity for h in hits) < self.min_similarity and not any(h.keyword_rank == 1 for h in hits):
            return Answer(answer=NOT_IN_DOCS, abstained=True, reason="low_relevance", retrieved=len(hits))
        out = self.llm.complete(PROMPT, build_user_prompt(question, hits)).strip()
        if out.startswith("NOT_FOUND"):
            return Answer(answer=NOT_IN_DOCS, abstained=True, reason="model_not_found", retrieved=len(hits))
        cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", out)})
        if not cited or any(n < 1 or n > len(hits) for n in cited):
            return Answer(answer=NOT_IN_DOCS, abstained=True, reason="invalid_citations", retrieved=len(hits))
        cits = [Citation(n=n, doc_id=hits[n - 1].chunk.doc_id, title=hits[n - 1].chunk.title,
                         heading=hits[n - 1].chunk.heading, chunk_id=hits[n - 1].chunk.id,
                         snippet=hits[n - 1].chunk.text[:160]) for n in cited]
        return Answer(answer=out, citations=cits, abstained=False, retrieved=len(hits))
