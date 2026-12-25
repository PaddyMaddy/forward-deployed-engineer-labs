import os

import redis

QUEUE = "summary:jobs"


def client() -> redis.Redis:
    # redis-py 8 sets a 5 s socket timeout by default: keep it longer than the worker's BRPOP wait (5 s)
    return redis.Redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"), decode_responses=True, socket_timeout=15)
