"""Consume ticket events with at-least-once delivery: process first, commit the offset after.   python consumer.py"""
from __future__ import annotations

import os

from confluent_kafka import Consumer, KafkaException

from events import TicketEvent
from processor import Processor

CONFIG = {
    "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP", "localhost:9092"),
    "group.id": "ticket-state-builder",
    "enable.auto.commit": False,          # we commit ourselves, only after the event is safely processed
    "auto.offset.reset": "earliest",
    "isolation.level": "read_committed",
}


def main(max_idle_polls: int = 10) -> None:
    c, proc, idle = Consumer(CONFIG), Processor("ticket_state.db"), 0
    c.subscribe(["ticket-events"])
    try:
        while idle < max_idle_polls:
            msg = c.poll(1.0)
            if msg is None:
                idle += 1
                continue
            if msg.error():
                raise KafkaException(msg.error())
            idle = 0
            outcome = proc.handle(TicketEvent.from_bytes(msg.value()))
            print(f"p{msg.partition()}@{msg.offset()} {msg.key().decode()} -> {outcome}", flush=True)
            c.commit(message=msg, asynchronous=False)       # crash before this line = the event comes again
    finally:
        c.close()
    print(proc.state())


if __name__ == "__main__":
    main()
