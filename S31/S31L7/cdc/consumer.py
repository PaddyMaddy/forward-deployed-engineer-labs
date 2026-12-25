"""Consume the Debezium topic and apply each change to the new schema. Offsets are committed only after the
database commit, so a crash replays changes (at least once) and the upsert makes that harmless.

    python -m cdc.consumer --max-idle 10
"""
from __future__ import annotations

import json
import os
import sys
import time

import psycopg
from confluent_kafka import Consumer

from cdc.transform import apply

TOPIC = "legacy.legacy.custmast"          # <topic.prefix>.<schema>.<table>


def main(max_idle: float = 10) -> int:
    c = Consumer({"bootstrap.servers": os.getenv("KAFKA", "localhost:9092"), "group.id": "crm-sync",
                  "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.subscribe([TOPIC])
    applied, idle_since = 0, time.monotonic()
    with psycopg.connect(os.getenv("TARGET_URL", "postgresql://postgres:change-me-locally@localhost:5434/crm")) as db:
        while time.monotonic() - idle_since < max_idle:
            msg = c.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                print("kafka error:", msg.error(), flush=True)
                continue
            idle_since = time.monotonic()
            if msg.value() is None:                 # tombstone after a delete: nothing to do
                c.commit(msg)
                continue
            with db.transaction():
                print(apply(db, json.loads(msg.value())), flush=True)
            c.commit(msg)
            applied += 1
    c.close()
    print(f"applied {applied} change events", flush=True)
    return applied


if __name__ == "__main__":
    main(float(sys.argv[sys.argv.index("--max-idle") + 1]) if "--max-idle" in sys.argv else 10)
