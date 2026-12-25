"""Runbook retrieval (BM25 over the runbook sections). Returns the best runbook with its ID so answers can cite it."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

WORD = re.compile(r"[a-z0-9]+")
STOP = set("a an and are the to of in on for is it be with every few my our your this that not no do does did "
           "received from at by as or".split())


def toks(text: str) -> list[str]:
    return [w for w in WORD.findall(text.lower()) if w not in STOP]


@dataclass
class Runbook:
    id: str
    title: str
    category: str
    body: str

    def section(self, name: str) -> str:
        m = re.search(rf"## {name}\n(.*?)(?=\n## |\Z)", self.body, re.S)
        return m.group(1).strip() if m else ""


def load(folder: str | Path) -> list[Runbook]:
    out = []
    for p in sorted(Path(folder).glob("*.md")):
        head, body = p.read_text(encoding="utf-8").split("---\n", 2)[1:]
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        out.append(Runbook(meta["id"], meta["title"], meta["category"], body))
    return out


class RunbookRAG:
    def __init__(self, runbooks: list[Runbook]):
        self.rbs = runbooks
        self.docs = [toks(r.title + " " + r.body) for r in runbooks]
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        self.df = Counter(t for d in self.docs for t in set(d))

    def search(self, query: str, k1: float = 1.5, b: float = 0.75) -> tuple[Runbook | None, float]:
        q, n, best = set(toks(query)), len(self.docs), (None, 0.0)
        for rb, d in zip(self.rbs, self.docs):
            tf, s = Counter(d), 0.0
            for t in q & set(d):
                idf = math.log(1 + (n - self.df[t] + 0.5) / (self.df[t] + 0.5))
                s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / self.avg))
            if s > best[1]:
                best = (rb, s)
        return best if best[1] >= 2.5 else (None, best[1])     # below 2.5 the match is too weak to act on
