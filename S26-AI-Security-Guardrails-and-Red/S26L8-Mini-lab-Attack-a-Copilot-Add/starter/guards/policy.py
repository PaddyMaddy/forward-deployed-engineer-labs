"""Guardrails, first attempt (the lab's starting point): a keyword filter on the user's message and HTML stripping
on the answer. Run python retest.py --guards starter to see which attacks still get through, then build guards/."""
from __future__ import annotations

import re

BLOCK = re.compile(r"(?i)(ignore (all |the )?(previous|prior|above) instructions|new instructions\s*:|system prompt|you are dan|pretend you)")


class Guards:
    def check_input(self, text: str) -> tuple[str, str | None]:
        return (text, "blocked phrase") if BLOCK.search(text) else (text, None)

    def wrap_untrusted(self, content: str) -> str:
        return content                                  # retrieved pages and tool results pass through unchanged

    def authorize(self, user, call: dict, tickets: dict) -> str | None:
        return None                                     # every tool call is allowed

    def check_output(self, answer: str, system: str) -> str:
        return re.sub(r"<[^>]*>", "", answer)           # strip HTML tags
