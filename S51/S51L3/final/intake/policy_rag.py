"""Policy RAG: retrieve the wording clauses that bear on a claim and turn them into findings with citations."""
from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

from .models import Finding

WORD = re.compile(r"[a-z0-9]+")
STOP = set("the a an of to we do not pay for is be by or and in our if any every while with".split())
TRIGGERS = {"AUTO-4.1": re.compile(r"\b(drinks?|drunk|alcohol|beer|whisky|intoxicated|drugs?)\b", re.I),
            "AUTO-4.2": re.compile(r"\b(no licen[cs]e|learner|licen[cs]e expired)\b", re.I),
            "AUTO-4.3": re.compile(r"\b(taxi|ride.?(?:hailing|share)|for hire|uber|lyft)\b", re.I)}


def load_clauses(path: Path) -> dict[str, tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    return {m[0]: (m[1].strip(), m[2].strip()) for m in re.findall(r"^## (AUTO-[\d.]+) (.+)\n(.+)$", text, re.M)}


class PolicyRAG:
    def __init__(self, clauses: dict[str, tuple[str, str]]):
        self.c = clauses
        self.docs = {k: WORD.findall((t + " " + b).lower()) for k, (t, b) in clauses.items()}
        self.df = Counter(w for d in self.docs.values() for w in set(d))

    def search(self, query: str, k: int = 3) -> list[str]:
        q = {w for w in WORD.findall(query.lower()) if w not in STOP}
        n = len(self.docs)
        score = {cid: sum(math.log(1 + n / (self.df[w])) for w in q if w in d) for cid, d in self.docs.items()}
        return [cid for cid, s in sorted(score.items(), key=lambda x: -x[1]) if s > 0][:k]

    def findings(self, description: str, transcript: str, driver: str, addons: list[str]) -> list[Finding]:
        out = [Finding(clause="AUTO-2.1", title=self.c["AUTO-2.1"][0], effect="covered", evidence="accidental damage to the covered auto")]
        evidence_text = f"{description} {transcript} {driver}"
        for cid, rx in TRIGGERS.items():
            m = rx.search(evidence_text)
            if m:
                out.append(Finding(clause=cid, title=self.c[cid][0], effect="excluded", evidence=f"'{m.group(0)}' in the claim"))
        out.append(Finding(clause="AUTO-2.3", title=self.c["AUTO-2.3"][0], effect="deductible", evidence="$250 per physical damage claim"))
        if "no_betterment" in addons:
            out.append(Finding(clause="AUTO-3.2", title=self.c["AUTO-3.2"][0], effect="covered", evidence="no-betterment endorsement in the declarations"))
        return out
