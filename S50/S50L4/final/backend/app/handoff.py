"""Hand-off rules and the human-agent queue (Redis Stream support:handoff + the conversation status in the database)."""
from __future__ import annotations

import re

from .settings import STREAM_HANDOFF

ANGRY = re.compile(r"\b(angry|terrible|useless|worst|ridiculous|complaint)\b", re.I)


def reason_for(intent_name: str, text: str, misses: int) -> str | None:
    if intent_name == "human":
        return "customer asked for a person"
    if ANGRY.search(text):
        return "customer is upset"
    if misses >= 2:
        return "bot could not answer twice"
    return None


def enqueue(r, conversation_id: int, reason: str, priority: str = "normal") -> str:
    return r.xadd(STREAM_HANDOFF, {"conversation_id": str(conversation_id), "reason": reason, "priority": priority})


def queue(r) -> list[dict]:
    out = []
    for msg_id, f in r.xrange(STREAM_HANDOFF):
        d = {(k.decode() if isinstance(k, bytes) else k): (v.decode() if isinstance(v, bytes) else v) for k, v in f.items()}
        out.append({"id": msg_id.decode() if isinstance(msg_id, bytes) else msg_id, **d})
    return out
