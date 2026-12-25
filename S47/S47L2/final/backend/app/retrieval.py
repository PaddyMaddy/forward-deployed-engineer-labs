"""Hybrid retrieval: vector + keyword candidates (both ACL-filtered), fused with Reciprocal Rank Fusion."""
from __future__ import annotations

from .models import Hit, Principal


def hybrid_search(store, embedder, p: Principal, query: str, k: int = 4, candidates: int = 20,
                  rrf_k: int = 60, doc_filter: list[str] | None = None, min_vector_sim: float = 0.05) -> list[Hit]:
    qvec = embedder.embed([query])[0]
    # Orthogonal vectors carry no meaning; drop them so a pure keyword query (a document ID) is not diluted.
    vec = [(c, s) for c, s in store.vector_search(p, qvec, candidates, doc_filter) if s >= min_vector_sim]
    kw = store.keyword_search(p, query, candidates, doc_filter)
    hits: dict[str, Hit] = {}
    for rank, (c, sim) in enumerate(vec, 1):
        hits[c.id] = Hit(chunk=c, score=1 / (rrf_k + rank), similarity=round(sim, 4), vector_rank=rank)
    for rank, (c, _) in enumerate(kw, 1):
        h = hits.get(c.id) or Hit(chunk=c, score=0.0)
        h.score += 1 / (rrf_k + rank)
        h.keyword_rank = rank
        hits[c.id] = h
    return sorted(hits.values(), key=lambda h: -h.score)[:k]
