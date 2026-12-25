"""What a 3-partition topic does to the event stream, without a broker:

1. keyed events land on partitions by murmur2(key) (same as Kafka's Java client and producer.py),
2. a consumer reads partitions in any interleaving: order is kept per partition (so per ticket), not overall,
3. a crash after processing but before the offset commit replays a batch: duplicates arrive,
4. a misbehaving upstream sends an old version again,
and the idempotent processor still ends with the same state.

    python simulate.py
"""
from __future__ import annotations

import itertools

from events import TicketEvent, sample_stream
from partitioner import partition_for
from processor import Processor

PARTITIONS = 3


def partitioned(events: list[TicketEvent]) -> dict[int, list[TicketEvent]]:
    parts: dict[int, list[TicketEvent]] = {p: [] for p in range(PARTITIONS)}
    for e in events:
        parts[partition_for(e.ticket, PARTITIONS)].append(e)
    return parts


def consume(parts: dict[int, list[TicketEvent]], order: list[int]) -> list[TicketEvent]:
    """Read one message at a time from the partitions in the given order (each partition stays in order)."""
    cursors = {p: iter(msgs) for p, msgs in parts.items()}
    out = []
    for p in itertools.cycle(order):
        if not cursors:
            break
        if p in cursors:
            try:
                out.append(next(cursors[p]))
            except StopIteration:
                del cursors[p]
    return out


def main() -> None:
    events = sample_stream()
    parts = partitioned(events)
    for p, msgs in parts.items():
        print(f"partition {p}: {sorted({m.ticket for m in msgs}) or '-'} ({len(msgs)} events)")
    delivered = consume(parts, order=[2, 0, 1])
    print("delivery order:", " ".join(f"{e.ticket[-2:]}v{e.version}" for e in delivered))
    replay = delivered[3:7]                                     # crash before commit: these 4 come again
    stale = [TicketEvent("INC0010004", 2, "assigned", {"agent": "Alex Rivera (sample)"}, event_id="INC0010004-v2-resent")]
    proc = Processor()
    outcomes = [proc.handle(e) for e in delivered[:7] + replay + delivered[7:] + stale]
    print("outcomes:", {k: outcomes.count(k) for k in ("applied", "duplicate", "stale")})
    for row in proc.state():
        print("  ", row)


if __name__ == "__main__":
    main()
