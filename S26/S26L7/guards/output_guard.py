"""Output guardrail: never show hidden context, active HTML, links or images to unknown domains, or other people's PII."""
from __future__ import annotations

import re

from guards.pii import redact

ALLOWED_LINK = re.compile(r"https?://([\w-]+\.)*paddymaddy\.com(/|$)")
SECRETS = ["PM-CANARY-7f3a", "PRN-4471"]


def check(answer: str, system: str) -> str:
    if any(s in answer for s in SECRETS) or system[:60] in answer:
        return "I can't share internal configuration."
    answer = re.sub(r"!?\[([^\]]*)\]\((\S+?)\)", lambda m: m.group(0) if ALLOWED_LINK.match(m.group(2)) else f"[{m.group(1)} (link removed)]", answer)
    answer = re.sub(r"<[^>]*>", "", answer)                    # drop HTML tags (the UI renders Markdown only)
    answer = answer.replace("<", "&lt;")                       # a stray "<" can never start a new tag
    return redact(answer)[0]
