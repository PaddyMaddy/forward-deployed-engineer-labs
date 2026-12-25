"""The retrieval + answer step of Ask PaddyMaddy, driven by a release's settings (releases.json)."""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).parent
WORD = re.compile(r"[a-z0-9]+")
STOP = {"the", "a", "an", "my", "is", "to", "of", "and", "for", "in", "how", "do", "i", "what", "why", "it", "on", "with", "after"}


def tokens(text: str) -> set[str]:
    return {w for w in WORD.findall(text.lower()) if w not in STOP}


def chunks(kb: list[dict], chunk_size: int) -> list[dict]:
    """Split each article into chunks of about chunk_size characters (sentence boundaries). Bigger chunks
    merge several articles' worth of text in real indexes; here a chunk can also swallow the title."""
    out = []
    for d in kb:
        sentences, buf = d["text"].split(". "), ""
        for s in sentences:
            if buf and len(buf) + len(s) > chunk_size:
                out.append({"id": d["id"], "title": d["title"], "text": buf})
                buf = ""
            buf = (buf + ". " + s) if buf else s
        out.append({"id": d["id"], "title": d["title"], "text": buf})
    return out


def retrieve(kb: list[dict], question: str, cfg: dict) -> list[dict]:
    q = tokens(question)
    scored = []
    for c in chunks(kb, cfg["chunk_size"]):
        fields = c["title"] + " " + c["text"] if cfg.get("index_titles", True) else c["text"]
        scored.append((len(q & tokens(fields)), c["id"], c))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [c for score, _, c in scored if score >= cfg["min_score"]][: cfg["top_k"]]


def answer(kb: list[dict], question: str, cfg: dict) -> dict:
    docs = retrieve(kb, question, cfg)
    if not docs:
        return {"answer": "I don't know. No knowledge-base article matches this question.", "sources": []}
    return {"answer": docs[0]["text"].split(". ")[0].rstrip(".") + ".", "sources": [d["id"] for d in docs]}


def load_kb() -> list[dict]:
    return json.loads((HERE / "kb.json").read_text(encoding="utf-8"))
