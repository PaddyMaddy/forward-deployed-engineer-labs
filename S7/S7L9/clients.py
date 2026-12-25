"""Connect to MongoDB and Redis. Real servers when MONGO_URL / REDIS_URL are set; otherwise in-memory emulators
(mongomock, fakeredis) that accept the same pymongo / redis-py calls, so the demo runs with no server at all.

Real servers:  docker run -d -p 27017:27017 mongo:9.0     docker run -d -p 6379:6379 redis:8
               MONGO_URL=mongodb://localhost:27017       REDIS_URL=redis://localhost:6379/0
"""
from __future__ import annotations

import os


def mongo():
    if os.getenv("MONGO_URL"):
        from pymongo import MongoClient
        return MongoClient(os.environ["MONGO_URL"], serverSelectionTimeoutMS=3000), "MongoDB at MONGO_URL"
    import mongomock
    return mongomock.MongoClient(), "mongomock (in-memory emulator)"


def redis_client():
    if os.getenv("REDIS_URL"):
        import redis
        return redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True), "Redis at REDIS_URL"
    import fakeredis
    return fakeredis.FakeRedis(decode_responses=True), "fakeredis (in-memory emulator)"
