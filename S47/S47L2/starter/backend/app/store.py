"""In-memory store with the same contract as the pgvector store: ACL pre-filter, vector search, BM25 keyword search.

The ACL filter runs BEFORE ranking (like `WHERE tenant = %s AND groups && %s` in SQL), so a chunk the user may not
read can never reach the prompt, the citations or the logs.
"""
from __future__ import annotations

import math
from collections import Counter

from .embeddings import cosine, tokens
from .models import Chunk, Principal


def allowed(p: Principal, c: Chunk) -> bool:
    return c.tenant == p.tenant and bool(set(c.groups) & set(p.groups))


class InMemoryStore:
    def __init__(self, embedder):
        self.embedder = embedder
        self.chunks: dict[str, Chunk] = {}
        self.vectors: dict[str, list[float]] = {}

    def upsert(self, chunks: list[Chunk]) -> int:
        vecs = self.embedder.embed([f"{c.title}. {c.heading}. {c.text}" for c in chunks])
        for c, v in zip(chunks, vecs):
            self.chunks[c.id], self.vectors[c.id] = c, v
        return len(chunks)

    def visible(self, p: Principal, doc_filter: list[str] | None = None) -> list[Chunk]:
        return [c for c in self.chunks.values() if allowed(p, c) and (not doc_filter or c.doc_id in doc_filter)]

    def documents(self, p: Principal) -> list[dict]:
        seen: dict[str, dict] = {}
        for c in self.visible(p):
            seen.setdefault(c.doc_id, {"doc_id": c.doc_id, "title": c.title, "classification": c.classification,
                                       "updated": c.updated})
        return sorted(seen.values(), key=lambda d: d["doc_id"])

    def vector_search(self, p: Principal, qvec: list[float], k: int, doc_filter=None) -> list[tuple[Chunk, float]]:
        scored = [(c, cosine(qvec, self.vectors[c.id])) for c in self.visible(p, doc_filter)]
        return sorted(scored, key=lambda x: -x[1])[:k]

    def keyword_search(self, p: Principal, query: str, k: int, doc_filter=None,
                       k1: float = 1.5, b: float = 0.75) -> list[tuple[Chunk, float]]:
        """Okapi BM25 over the chunks this principal may read (stands in for PostgreSQL full-text search)."""
        docs = self.visible(p, doc_filter)
        if not docs:
            return []
        toks = {c.id: tokens(f"{c.doc_id} {c.title} {c.heading} {c.text}") for c in docs}
        avg = sum(len(t) for t in toks.values()) / len(docs)
        df = Counter(t for ts in toks.values() for t in set(ts))
        q = set(tokens(query))
        out = []
        for c in docs:
            tf, dl, s = Counter(toks[c.id]), len(toks[c.id]), 0.0
            for t in q:
                if tf[t]:
                    idf = math.log(1 + (len(docs) - df[t] + 0.5) / (df[t] + 0.5))
                    s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * dl / avg))
            if s > 0:
                out.append((c, s))
        return sorted(out, key=lambda x: -x[1])[:k]
