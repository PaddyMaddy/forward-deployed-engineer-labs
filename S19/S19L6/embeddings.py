"""A local, deterministic embedding model for the exercises: no download, no API key, runs on any CPU.

It hashes words and word pairs into a fixed-size vector (the "hashing trick"), so texts that share words
end up close together. It does NOT understand synonyms ("remote access" vs "VPN"): exactly the weakness that
query rewriting and multi-query fix in this lesson. In production swap it for a real embedding model, for
example OpenAIEmbeddings(model="text-embedding-3-small") or a sentence-transformers model; nothing else changes.
"""
from __future__ import annotations

import hashlib
import math
import re

from langchain_core.embeddings import Embeddings

STOP = set("a an the and or of to in on for is are be with your you it its at by from as this that do does i my me we our "
           "what how when who can if than then".split())


def tokens(text: str) -> list[str]:
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    return [w[:-1] if len(w) > 4 and w.endswith("s") else w for w in words]       # tiny stemmer: plurals


class HashingEmbeddings(Embeddings):
    def __init__(self, dim: int = 1024):
        self.dim = dim

    def _vec(self, text: str) -> list[float]:
        v = [0.0] * self.dim
        toks = tokens(text)
        for feat in toks + [a + "_" + b for a, b in zip(toks, toks[1:])]:
            h = int.from_bytes(hashlib.blake2b(feat.encode(), digest_size=8).digest(), "big")
            v[h % self.dim] += 1.0 if (h >> 63) & 1 else -1.0
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)
