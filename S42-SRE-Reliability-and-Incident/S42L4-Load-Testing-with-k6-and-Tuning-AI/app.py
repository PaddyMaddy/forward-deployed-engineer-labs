"""Ask PaddyMaddy: a small AI answer service for the reliability demos.

POST /answer {"question": "..."}  -> retrieves knowledge-base articles, asks the model (retries, then a fallback model
                                    when configured), returns answer + sources
GET  /health                     -> liveness and the active release
GET  /metrics                    -> Prometheus metrics (requests, latency histogram, model calls, cache)

The model is a FAKE model with a configurable latency and failure rate, so load tests and incidents are reproducible
without a paid LLM. Swap FakeModel for your real client (same async answer() method) in a real deployment.
Settings come from environment variables (see Settings) so the same code runs every scenario.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import random
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Histogram, generate_latest
from pydantic import BaseModel

HERE = Path(__file__).parent
WORD = re.compile(r"[a-z0-9]+")
STOP = {"the", "a", "an", "my", "is", "to", "of", "and", "for", "in", "how", "do", "i", "what", "why", "it", "on", "with", "after"}


@dataclass
class Settings:
    release: str = field(default_factory=lambda: os.getenv("RELEASE", "v42"))
    model: str = field(default_factory=lambda: os.getenv("MODEL", "large"))            # large | small
    large_ms: int = field(default_factory=lambda: int(os.getenv("LARGE_MS", "900")))
    small_ms: int = field(default_factory=lambda: int(os.getenv("SMALL_MS", "250")))
    error_rate: float = field(default_factory=lambda: float(os.getenv("MODEL_ERROR_RATE", "0")))
    cache: str = field(default_factory=lambda: os.getenv("CACHE", "none"))               # none | memory | redis
    cache_ttl: int = field(default_factory=lambda: int(os.getenv("CACHE_TTL", "300")))
    top_k: int = field(default_factory=lambda: int(os.getenv("TOP_K", "2")))
    max_concurrency: int = field(default_factory=lambda: int(os.getenv("MAX_CONCURRENCY", "64")))
    retries: int = field(default_factory=lambda: int(os.getenv("RETRIES", "0")))
    fallback: str = field(default_factory=lambda: os.getenv("FALLBACK_MODEL", ""))          # "" | small | large
    seed: int = field(default_factory=lambda: int(os.getenv("SEED", "7")))
    kb_path: str = field(default_factory=lambda: os.getenv("KB_PATH", str(HERE / "kb.json")))


class ModelError(RuntimeError):
    pass


class FakeModel:
    """Stands in for an LLM API: sleeps like one, fails like one (HTTP 503 from the provider)."""

    def __init__(self, s: Settings):
        self.s, self.rng = s, random.Random(s.seed)

    async def answer(self, question: str, docs: list[dict], model: str = "large") -> str:
        base = self.s.large_ms if model == "large" else self.s.small_ms
        await asyncio.sleep(base * (1 + 0.1 * len(docs)) * self.rng.uniform(0.85, 1.15) / 1000)
        if self.rng.random() < self.s.error_rate:
            raise ModelError("model provider returned 503")
        if not docs:
            return "I don't know. No knowledge-base article matches this question."
        first = docs[0]["text"].split(". ")[0].rstrip(".")
        return f"{first}. (Source: {docs[0]['id']} {docs[0]['title']})"


class MemoryCache:
    def __init__(self, ttl: int):
        self.ttl, self.data = ttl, {}

    async def get(self, key: str) -> str | None:
        hit = self.data.get(key)
        if hit and hit[0] > time.monotonic():
            return hit[1]
        self.data.pop(key, None)
        return None

    async def set(self, key: str, value: str) -> None:
        if self.ttl > 0:
            self.data[key] = (time.monotonic() + self.ttl, value)


class RedisCache:
    """Same interface on Redis (needs a Redis server and the redis package: REDIS_URL=redis://localhost:6379/0)."""

    def __init__(self, ttl: int):
        import redis.asyncio as redis  # optional dependency
        self.ttl, self.r = ttl, redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

    async def get(self, key: str) -> str | None:
        return await self.r.get(key)

    async def set(self, key: str, value: str) -> None:
        if self.ttl > 0:
            await self.r.set(key, value, ex=self.ttl)


def tokens(text: str) -> set[str]:
    return {w for w in WORD.findall(text.lower()) if w not in STOP}


def retrieve(kb: list[dict], question: str, top_k: int) -> list[dict]:
    q = tokens(question)
    scored = sorted(((len(q & tokens(d["title"] + " " + d["text"])), d["id"], d) for d in kb), key=lambda x: (-x[0], x[1]))
    return [d for score, _, d in scored if score > 0][:top_k]


class Ask(BaseModel):
    question: str


def create_app(s: Settings | None = None) -> FastAPI:
    s = s or Settings()
    raw = Path(s.kb_path).read_text(encoding="utf-8")
    kb = [json.loads(l) for l in raw.splitlines() if l.strip()] if s.kb_path.endswith(".jsonl") else json.loads(raw)
    model = FakeModel(s)
    cache = {"none": None, "memory": MemoryCache(s.cache_ttl), "redis": None}[s.cache] if s.cache != "redis" else RedisCache(s.cache_ttl)
    gate = asyncio.Semaphore(s.max_concurrency)
    reg = CollectorRegistry()
    requests = Counter("http_requests_total", "HTTP requests", ["route", "code"], registry=reg)
    latency = Histogram("http_request_duration_seconds", "Request latency", ["route"], registry=reg,
                        buckets=(0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8))
    llm = Counter("llm_requests_total", "Model calls", ["model", "outcome"], registry=reg)
    cache_c = Counter("answer_cache_total", "Answer cache lookups", ["result"], registry=reg)
    app = FastAPI(title="Ask PaddyMaddy", version=s.release)
    app.state.settings = s

    @app.middleware("http")
    async def measure(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        route = request.url.path
        if route != "/metrics":
            requests.labels(route, str(response.status_code)).inc()
            latency.labels(route).observe(time.perf_counter() - start)
        return response

    @app.get("/health")
    def health():
        return {"status": "ok", "release": s.release, "model": s.model, "cache": s.cache}

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(reg), media_type=CONTENT_TYPE_LATEST)

    @app.post("/answer")
    async def answer(body: Ask):
        key = hashlib.sha256(f"{s.model}|{s.top_k}|{' '.join(sorted(tokens(body.question)))}".encode()).hexdigest()
        if cache:
            hit = await cache.get(key)
            cache_c.labels("hit" if hit else "miss").inc()
            if hit:
                return {**json.loads(hit), "cached": True}
        docs = retrieve(kb, body.question, s.top_k)
        text, used = None, s.model
        async with gate:
            for attempt in range(1 + s.retries):                 # retry the same model on a provider error
                try:
                    text = await model.answer(body.question, docs, s.model)
                    break
                except ModelError:
                    llm.labels(s.model, "error").inc()
            if text is None and s.fallback:                         # then degrade to the fallback model once
                try:
                    text, used = await model.answer(body.question, docs, s.fallback), s.fallback
                except ModelError:
                    llm.labels(s.fallback, "error").inc()
        if text is None:
            return JSONResponse(status_code=503, content={"error": "model provider returned 503", "release": s.release})
        llm.labels(used, "ok").inc()
        out = {"answer": text, "sources": [d["id"] for d in docs], "release": s.release, "model": used}
        if cache:
            await cache.set(key, json.dumps(out))
        return {**out, "cached": False}

    return app


app = create_app()
