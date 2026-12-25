"""Help-center RAG: BM25 over the help sections, extractive answer with citations, or "not found"."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

WORD = re.compile(r"[a-z0-9]+")
STOP = set("a an and are the to of in on for is it be with i my me can do does how what when where you your we our long "
           "take takes will get much many order orders".split())
SYN = {"refunded": "refund", "money": "refund", "deliver": "delivery", "delivered": "delivery", "arrive": "delivery",
       "ship": "shipping", "shipped": "shipping", "cancel": "cancelling", "address": "address", "broken": "damaged"}


def toks(t: str) -> list[str]:
    out = []
    for w in WORD.findall(t.lower()):
        if w in STOP:
            continue
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(SYN.get(w, w))
    return out


@dataclass
class Section:
    doc: str
    title: str
    heading: str
    text: str


def load(folder: str | Path) -> list[Section]:
    out = []
    for p in sorted(Path(folder).glob("*.md")):
        title, cur = "", None
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("## "):
                cur = Section(p.stem, title, line[3:].strip(), "")
                out.append(cur)
            elif cur and line.strip():
                cur.text += (" " if cur.text else "") + line.strip()
    return out


class HelpCenter:
    def __init__(self, sections: list[Section], min_score: float = 1.2):
        self.s, self.min = sections, min_score
        self.docs = [toks(f"{x.title} {x.heading} {x.heading} {x.text}") for x in sections]   # headings count twice
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        self.df = Counter(t for d in self.docs for t in set(d))

    def search(self, q: str, k: int = 2) -> list[tuple[Section, float]]:
        qs, n, out = set(toks(q)), len(self.docs), []
        for sec, d in zip(self.s, self.docs):
            tf = Counter(d)
            sc = sum(math.log(1 + (n - self.df[t] + 0.5) / (self.df[t] + 0.5)) * tf[t] * 2.5 / (tf[t] + 1.5 * (0.25 + 0.75 * len(d) / self.avg))
                     for t in qs if tf[t])
            if sc >= self.min:
                out.append((sec, sc))
        return sorted(out, key=lambda x: -x[1])[:k]

    def answer(self, q: str) -> dict:
        hits = self.search(q)
        if not hits:
            return {"text": "I couldn't find that in our help center.", "citations": [], "found": False}
        qs, best = set(toks(q)), []
        for i, (sec, _) in enumerate(hits, 1):
            for sent in re.split(r"(?<=\.)\s+", sec.text):
                best.append((len(qs & set(toks(sent))), -i, sent, i))
        best = [b for b in sorted(best, reverse=True)[:2] if b[0] > 0]
        text = " ".join(f"{s} [{i}]" for _, _, s, i in best)
        return {"text": text, "found": True,
                "citations": [{"n": i, "doc": sec.doc, "title": f"{sec.title} > {sec.heading}"} for i, (sec, _) in enumerate(hits, 1)]}
