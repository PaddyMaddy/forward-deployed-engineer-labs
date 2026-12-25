"""Grounded answers: numbered sources in the prompt, [n] citations in the reply, a check that every citation exists,
and abstention when nothing relevant was retrieved."""
from __future__ import annotations

import re

from langchain_core.messages import HumanMessage, SystemMessage

SYSTEM = ("You answer PaddyMaddy employees' questions using ONLY the numbered sources. After every sentence put the "
          "number of the source it comes from in square brackets, e.g. [2]. If the sources do not contain the answer, "
          "reply exactly: I don't know based on the documents I can access.")
ABSTAIN = "I don't know based on the documents I can access."


def build_prompt(question: str, sources: list[dict]) -> list:
    numbered = "\n".join(f"[{i}] ({s['title']}, updated {s['updated']}) {s['text']}" for i, s in enumerate(sources, 1))
    return [SystemMessage(SYSTEM), HumanMessage(f"Sources:\n{numbered}\n\nQuestion: {question}")]


def offline_rules(messages, tools):
    """Offline stand-in: quotes each source line it was given, best first, with its number.
    A real model writes its own sentences from the same sources and cites them the same way."""
    found = re.findall(r"^\[(\d+)\] \(.*?\) (.+)$", messages[-1].content, re.M)
    return " ".join(f"{text} [{n}]" for n, text in found) if found else ABSTAIN


def check_citations(answer: str, n_sources: int) -> tuple[str, list[int]]:
    """Remove citations that point to no source (a classic hallucination) and return the ones that are valid."""
    cited = [int(x) for x in re.findall(r"\[(\d+)\]", answer)]
    bad = [c for c in cited if not 1 <= c <= n_sources]
    for c in bad:
        answer = answer.replace(f"[{c}]", "")
    return answer.strip(), sorted(set(c for c in cited if c not in bad))
