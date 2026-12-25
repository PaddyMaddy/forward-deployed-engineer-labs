"""Embedders. The store only needs `embed(texts) -> list[list[float]]`, so the model is injectable.

HashingEmbedder is a deterministic, offline stand-in used in the course lab and the tests: feature hashing of
words and word pairs, with a small synonym table so paraphrases land near each other the way they would with a
real embedding model. In production swap in OpenAIEmbedder (or Azure OpenAI) with the same dimension as the
pgvector column.
"""
from __future__ import annotations

import hashlib
import math
import os
import re

import httpx

WORD = re.compile(r"[a-z0-9][a-z0-9\-]*")
STOP = set("a an and are at be by can do does for from how i in is it its me my of on or our per the this to "
           "what when where which who why will with you your".split())
SYNONYMS = {"lodging": "hotel", "accommodation": "hotel", "stay": "hotel", "stays": "hotel", "nightly": "night",
            "airfare": "flight", "fly": "flight", "plane": "flight", "reimburse": "expense", "reimbursed": "expense",
            "reimbursement": "expense", "claim": "expense", "claims": "expense", "2fa": "mfa", "multi-factor": "mfa",
            "computer": "laptop", "notebook": "laptop", "salary": "compensation", "pay": "compensation",
            "paid": "compensation", "phishy": "phishing", "allowance": "diem", "deadline": "within"}


def tokens(text: str) -> list[str]:
    out = []
    for w in WORD.findall(text.lower()):
        if w in STOP:
            continue
        w = SYNONYMS.get(w, w)
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(SYNONYMS.get(w, w))
    return out


class HashingEmbedder:
    def __init__(self, dim: int = 256):
        self.dim = dim

    def _vec(self, text: str) -> list[float]:
        v = [0.0] * self.dim
        toks = tokens(text)
        feats = [(t, 1.0) for t in toks] + [(a + " " + b, 0.5) for a, b in zip(toks, toks[1:])]
        for feat, w in feats:
            h = hashlib.blake2b(feat.encode(), digest_size=8).digest()
            v[int.from_bytes(h[:4], "little") % self.dim] += w if h[4] & 1 else -w
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]


class OpenAIEmbedder:
    """Production embedder (needs OPENAI_API_KEY; not used in the tests). `dimensions` must match vector(256)."""

    def __init__(self, model: str | None = None, dim: int = 256):
        self.model = model or os.getenv("EMBED_MODEL", "text-embedding-3-small")
        self.dim = dim

    def embed(self, texts: list[str]) -> list[list[float]]:
        r = httpx.post("https://api.openai.com/v1/embeddings", timeout=30,
                       headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                       json={"model": self.model, "input": texts, "dimensions": self.dim})
        r.raise_for_status()
        return [d["embedding"] for d in r.json()["data"]]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))   # vectors are already unit length
