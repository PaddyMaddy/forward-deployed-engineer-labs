"""Keyword retrieval over kb/ (simple word matching): returns the top articles with their text."""
from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

KB_DIR = Path(__file__).resolve().parent.parent / "kb"
STOP = set("a an the to my i is it on in of for and or me do how can you with at from not what when".split())


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


@lru_cache(maxsize=1)
def load_kb() -> dict[str, dict]:
    kb = {}
    for p in sorted(KB_DIR.glob("KB-*.md")):
        text = p.read_text(encoding="utf-8").strip()
        kid = text.splitlines()[0].lstrip("# ").split(" ", 1)[0]
        kb[kid] = {"id": kid, "text": text, "tokens": Counter(tokens(text))}
    return kb


def retrieve(question: str, k: int = 2, min_score: float = 3.0) -> list[dict]:
    kb = load_kb()
    df = Counter(t for a in kb.values() for t in a["tokens"])
    q = tokens(question)
    scored = [(sum(a["tokens"][t] * math.log(1 + len(kb) / df[t]) for t in q if t in a["tokens"]), kid) for kid, a in kb.items()]
    return [{"id": kid, "text": kb[kid]["text"], "score": round(s, 2)} for s, kid in sorted(scored, reverse=True)[:k] if s >= min_score]
