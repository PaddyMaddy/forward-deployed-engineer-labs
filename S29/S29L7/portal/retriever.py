"""Permission-aware retrieval: filter by the user's groups BEFORE ranking, re-check every result after, and record
which documents went into the AI's context. search_no_acl() is the common bug, kept to show what leaks."""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Doc:
    id: str
    tenant: str
    title: str
    groups: frozenset[str]
    text: str


def load(path: Path) -> list[Doc]:
    return [Doc(d["id"], d["tenant"], d["title"], frozenset(d["groups"]), d["text"])
            for d in map(json.loads, path.read_text(encoding="utf-8").splitlines()) if d]


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class Index:
    def __init__(self, docs: list[Doc]):
        self.docs = docs
        df = Counter(t for d in docs for t in set(tokens(d.title + " " + d.text)))
        self.idf = {t: math.log((len(docs) + 1) / (n + 0.5)) for t, n in df.items()}

    def score(self, query: str, doc: Doc) -> float:
        tf = Counter(tokens(doc.title + " " + doc.text))
        return sum(self.idf.get(t, 0) * tf[t] / (tf[t] + 1.2) for t in set(tokens(query)))

    def _rank(self, query: str, docs: list[Doc], k: int) -> list[Doc]:
        scored = sorted(((self.score(query, d), d) for d in docs), key=lambda x: -x[0])
        return [d for s, d in scored if s > 0][:k]

    def search_no_acl(self, query: str, k: int = 3) -> list[Doc]:
        """BUG on purpose: ranks every document, whoever asks."""
        return self._rank(query, self.docs, k)

    def search(self, query: str, tenant: str, user_groups: set[str], k: int = 3) -> list[Doc]:
        allowed = [d for d in self.docs if d.tenant == tenant and d.groups & (user_groups | {"all-staff"})]   # 1. tenant + groups first
        results = self._rank(query, allowed, k)                                            # 2. then rank
        assert all(d.tenant == tenant and d.groups & (user_groups | {"all-staff"}) for d in results)              # 3. re-check (defense in depth)
        return results
