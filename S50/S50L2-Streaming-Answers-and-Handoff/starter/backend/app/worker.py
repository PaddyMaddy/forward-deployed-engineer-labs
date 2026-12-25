"""Workflow worker: python -m app.worker   (runs until stopped; one consumer of group 'automation')."""
import os

import redis

from . import settings
from .db import init_db, make_engine
from .workflows import process_once

if __name__ == "__main__":
    engine = make_engine(settings.DATABASE_URL)
    init_db(engine)
    r = redis.Redis.from_url(settings.REDIS_URL)
    name = os.getenv("WORKER_NAME", "worker-1")
    print(f"worker {name} reading {settings.STREAM_WORKFLOWS}", flush=True)
    while True:
        n = process_once(r, engine, consumer=name, block_ms=5000)
        if n:
            print(f"handled {n} event(s)", flush=True)
