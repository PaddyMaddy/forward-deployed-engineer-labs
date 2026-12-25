"""Keyword search (BM25), dense search (embeddings) and hybrid search with Reciprocal Rank Fusion, measured on
12 labeled queries: hit@1, hit@3 and MRR. Lexical wins on codes; dense wins on paraphrases; hybrid keeps both."""
from __future__ import annotations

import bm25s
import numpy as np

from common import embed, hit_at_k, load_kb, mrr, queries


class BM25:
    def __init__(self, docs):
        self.ids = [d["id"] for d in docs]
        self.r = bm25s.BM25()
        self.r.index(bm25s.tokenize([f"{d['title']} {d['text']}" for d in docs], stopwords="en", show_progress=False), show_progress=False)

    def rank(self, q: str) -> list[str]:
        res, _ = self.r.retrieve(bm25s.tokenize([q], stopwords="en", show_progress=False), k=len(self.ids), show_progress=False)
        return [self.ids[i] for i in res[0]]


class Dense:
    def __init__(self, docs):
        self.ids = [d["id"] for d in docs]
        self.m = embed([f"{d['title']}. {d['text']}" for d in docs])

    def rank(self, q: str) -> list[str]:
        return [self.ids[i] for i in np.argsort(-(self.m @ embed([q])[0]))]


def rrf(*rankings: list[str], k: int = 60) -> list[str]:
    """Reciprocal Rank Fusion: score = sum of 1 / (k + rank). No score scaling needed between methods."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for r, doc in enumerate(ranking, 1):
            scores[doc] = scores.get(doc, 0) + 1 / (k + r)
    return sorted(scores, key=scores.get, reverse=True)


def main() -> dict:
    docs, qs = load_kb(), queries()
    bm, de = BM25(docs), Dense(docs)
    runs = {"BM25": [bm.rank(q["q"]) for q in qs], "dense": [de.rank(q["q"]) for q in qs]}
    runs["hybrid (RRF)"] = [rrf(a, b) for a, b in zip(runs["BM25"], runs["dense"])]
    rel = [q["relevant"] for q in qs]
    print(f"{'method':<14} {'hit@1':>6} {'hit@3':>6} {'MRR':>6}")
    out = {}
    for name, ranked in runs.items():
        out[name] = {"hit@1": hit_at_k(ranked, rel, 1), "hit@3": hit_at_k(ranked, rel, 3), "mrr": round(mrr(ranked, rel), 3)}
        print(f"{name:<14} {out[name]['hit@1']:>6.2f} {out[name]['hit@3']:>6.2f} {out[name]['mrr']:>6.3f}")
    print("\nwhere they disagree (rank of the right article):")
    for q, a, b, c in zip(qs, *runs.values()):
        ra, rb, rc = (x.index(q["relevant"]) + 1 for x in (a, b, c))
        if ra != rb:
            print(f"  {q['q']!r:<45} BM25 #{ra}  dense #{rb}  hybrid #{rc}")
    return out


if __name__ == "__main__":
    main()
