"""Publish ticket events to Kafka (needs a broker: docker compose up -d).   python producer.py"""
from __future__ import annotations

import os

from confluent_kafka import Producer

from events import TicketEvent, sample_stream

TOPIC = "ticket-events"
CONFIG = {
    "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP", "localhost:9092"),
    "acks": "all",                       # wait for all in-sync replicas
    "enable.idempotence": True,          # no duplicates or reordering from producer retries
    "partitioner": "murmur2_random",     # same key -> same partition as Java clients
    "linger.ms": 5,
    "compression.type": "zstd",
}


def report(err, msg) -> None:
    if err:
        print(f"FAILED {msg.key().decode()}: {err}", flush=True)
    else:
        e = TicketEvent.from_bytes(msg.value())
        print(f"{e.ticket} v{e.version} {e.type:9} -> partition {msg.partition()} offset {msg.offset()}", flush=True)


def main() -> None:
    p = Producer(CONFIG)
    for e in sample_stream():
        p.produce(TOPIC, key=e.ticket.encode(), value=e.to_bytes(), on_delivery=report)
        p.poll(0)
    remaining = p.flush(10)
    print("not delivered:", remaining)


if __name__ == "__main__":
    main()
