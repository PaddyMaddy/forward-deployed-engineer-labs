"""Conversation memory: an LLM API is stateless, so the app decides what history to send each time.
Four strategies, with the token cost of each, so you can choose on purpose."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

import tiktoken

ENC = tiktoken.get_encoding("o200k_base")


def tokens(messages: list[dict]) -> int:
    return sum(len(ENC.encode(m["content"])) + 4 for m in messages)      # ~4 tokens of overhead per message


@dataclass
class Memory:
    system: str
    strategy: str = "full"                  # full | window | budget | summary
    window: int = 4                         # last N messages for "window"
    budget: int = 120                       # token budget for "budget" and "summary"
    summarize: Callable[[list[dict]], str] | None = None
    history: list[dict] = field(default_factory=list)
    summary: str = ""

    def add(self, role: str, content: str) -> None:
        self.history.append({"role": role, "content": content})

    def messages(self) -> list[dict]:
        sys_msg = [{"role": "system", "content": self.system}]
        h = self.history
        if self.strategy == "full":
            return sys_msg + h
        if self.strategy == "window":
            return sys_msg + h[-self.window:]
        keep: list[dict] = []
        for m in reversed(h):                                   # newest first, until the budget is used
            if tokens(keep + [m]) > self.budget:
                break
            keep.insert(0, m)
        dropped = h[:len(h) - len(keep)]
        if self.strategy == "budget" or not dropped:
            return sys_msg + keep
        self.summary = (self.summarize or extractive_summary)(dropped)
        return sys_msg + [{"role": "system", "content": f"Summary of earlier conversation: {self.summary}"}] + keep


FACT = re.compile(r"\d|\bI'?m\b|\bmy name\b|\b[A-Z]{2,}\d", re.I)


def extractive_summary(messages: list[dict]) -> str:
    """No-LLM summary: from each user message keep the sentences that carry facts (names, numbers, IDs), else its
    first sentence. Keeping only first sentences drops "My ticket is INC0010002": the trace shows it. An LLM summary
    is the upgrade, with the same rule in its prompt: never drop names, numbers or IDs."""
    facts = []
    for m in messages:
        if m["role"] != "user":
            continue
        sents = [x.strip().rstrip(".") for x in re.split(r"(?<=[.!?])\s+", m["content"]) if x.strip()]
        facts += [x for x in sents if FACT.search(x)] or sents[:1]
    return "; ".join(facts)
