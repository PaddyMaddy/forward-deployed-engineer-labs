"""Hybrid retrieval: BM25 keyword search + vector search, both permission-filtered, fused with reciprocal rank fusion.
Keywords catch exact terms (error codes, product names, "P1"); vectors catch paraphrases. RRF needs no score tuning."""
from __future__ import annotations

import math
from collections import Counter, defaultdict

from embeddings import tokens


class BM25:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1, self.b, self.docs = k1, b, {}

    def index(self, chunks) -> None:
        self.docs = {c.id: (c, Counter(tokens(c.text))) for c in chunks}
        self.avg = sum(sum(tf.values()) for _, tf in self.docs.values()) / max(1, len(self.docs))
        df = Counter(t for _, tf in self.docs.values() for t in tf)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def search(self, query: str, k: int, groups: list[str]):
        q = tokens(query)
        scored = []
        for c, tf in self.docs.values():
            if c.meta["access"] not in groups:                       # same permission pre-filter as the vector side
                continue
            length = sum(tf.values())
            s = sum(self.idf.get(t, 0) * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * length / self.avg))
                    for t in q if t in tf)
            if s > 0:
                scored.append((c, s))
        return sorted(scored, key=lambda x: -x[1])[:k]


def rrf(*ranked_lists, k: int = 60):
    scores, chunks = defaultdict(float), {}
    for ranked in ranked_lists:
        for rank, (c, _) in enumerate(ranked, start=1):
            scores[c.id] += 1 / (k + rank)
            chunks[c.id] = c
    return [chunks[i] for i in sorted(scores, key=scores.get, reverse=True)]
