"""Ticket events as they travel through Kafka: JSON value, the ticket number as the key."""
from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class TicketEvent:
    ticket: str                    # message key: all events of one ticket go to one partition
    version: int                   # 1, 2, 3 ... per ticket, set by the source system
    type: str                      # opened | assigned | commented | resolved
    data: dict = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))   # unique: the consumer's deduplication key

    def to_bytes(self) -> bytes:
        return json.dumps(asdict(self), sort_keys=True).encode()

    @staticmethod
    def from_bytes(raw: bytes) -> TicketEvent:
        return TicketEvent(**json.loads(raw))


def sample_stream() -> list[TicketEvent]:
    """Three tickets, four events each, in the order the service desk produced them."""
    steps = [("opened", {"priority": "P2"}), ("assigned", {"agent": "Maddy"}), ("commented", {"by": "Paddy"}), ("resolved", {})]
    out = []
    for round_ in range(4):
        for t in ("INC0010002", "INC0010004", "INC0010007"):
            kind, data = steps[round_]
            out.append(TicketEvent(t, round_ + 1, kind, data, event_id=f"{t}-v{round_ + 1}"))
    return out
