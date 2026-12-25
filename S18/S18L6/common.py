"""Shared pieces: the knowledge base, the embedding model and the labelled queries."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"      # 384 dimensions, CPU friendly


def load_kb() -> list[dict]:
    docs = []
    for p in sorted((HERE / "kb").glob("*.md")):
        lines = p.read_text(encoding="utf-8").splitlines()
        doc_id = lines[2].split(": ")[1]
        docs.append({"id": doc_id, "title": lines[0][2:], "text": " ".join(lines[4:]).strip(), "source": f"kb/{p.name}"})
    return docs


def queries() -> list[dict]:
    return [json.loads(x) for x in (HERE / "queries.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED_MODEL, device="cpu")


def embed(texts: list[str]) -> np.ndarray:
    return model().encode(texts, normalize_embeddings=True, show_progress_bar=False).astype("float32")


def hit_at_k(ranked_ids: list[list[str]], relevant: list[str], k: int = 3) -> float:
    return sum(r in ids[:k] for ids, r in zip(ranked_ids, relevant)) / len(relevant)


def mrr(ranked_ids: list[list[str]], relevant: list[str]) -> float:
    return sum(1 / (ids.index(r) + 1) if r in ids else 0 for ids, r in zip(ranked_ids, relevant)) / len(relevant)
