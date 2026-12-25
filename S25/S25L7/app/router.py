"""A small LiteLLM-style router: retries, timeouts, fallbacks, a circuit breaker per deployment, cost tracking with a
daily budget, and a degradation ladder (primary -> fallback -> small local model -> cached answer -> safe message).

The LiteLLM proxy offers most of this as configuration (config/litellm_config.yaml); writing it once by hand shows what
the settings do. Deployments here are FakeChatModel stand-ins; swap in real clients with the same create() signature.
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

import yaml

from app.fake_llm import FakeAPIError, FakeChatModel

SAFE_MESSAGE = "The assistant is busy right now. Your question was saved; please raise a ticket in the portal if it is urgent."


@dataclass
class Breaker:
    """Open after `threshold` failures in a row; after `cooldown_s` let one trial call through (half-open)."""
    threshold: int = 3
    cooldown_s: float = 30.0
    failures: int = 0
    opened_at: float | None = None

    def allow(self, now: float) -> bool:
        return self.opened_at is None or now - self.opened_at >= self.cooldown_s

    def success(self) -> None:
        self.failures, self.opened_at = 0, None

    def failure(self, now: float) -> bool:
        self.failures += 1
        if self.failures >= self.threshold and self.opened_at is None:
            self.opened_at = now
            return True                      # just opened
        if self.opened_at is not None:
            self.opened_at = now             # failed trial call: stay open, restart the cooldown
        return False


@dataclass
class CostTracker:
    prices: dict
    daily_usd: float
    spent: float = 0.0
    by_model: dict = field(default_factory=dict)

    def cost(self, name: str, usage: dict) -> float:
        p = self.prices[name]
        return (usage["prompt_tokens"] * p["input"] + usage["completion_tokens"] * p["output"]) / 1e6

    def add(self, name: str, usage: dict) -> float:
        c = self.cost(name, usage)
        self.spent += c
        self.by_model[name] = self.by_model.get(name, 0.0) + c
        return c


class Router:
    def __init__(self, deployments: dict[str, FakeChatModel], prices_file: str, retries: int = 1,
                 clock=time.monotonic, sleep=time.sleep):
        cfg = yaml.safe_load(open(prices_file, encoding="utf-8"))
        self.models, self.deployments = cfg["models"], deployments
        self.costs = CostTracker(self.models, cfg["budget"]["daily_usd"])
        self.soft = cfg["budget"]["soft_limit_share"]
        self.breakers = {n: Breaker() for n in deployments}
        self.cache: dict[str, str] = {}
        self.retries, self.clock, self.sleep = retries, clock, sleep
        self.events: list[str] = []
        self.errors: list[tuple[str, str]] = []

    @staticmethod
    def key(question: str) -> str:
        return " ".join(re.findall(r"[a-z0-9]+", question.lower()))

    def ladder(self) -> list[str]:
        if self.costs.spent >= self.costs.daily_usd:
            return []                                        # budget gone: no paid or local calls, cache or message only
        if self.costs.spent >= self.soft * self.costs.daily_usd:
            return ["small"]                                 # soft limit: cheapest model only
        return ["primary", "fallback", "small"]

    def call(self, name: str, messages: list[dict]) -> dict:
        last = None
        for attempt in range(self.retries + 1):
            try:
                return self.deployments[name].create(model=self.models[name]["model"], messages=messages)
            except FakeAPIError as e:
                last = e
                if e.status == 429 and attempt < self.retries:
                    self.sleep(0.05 * 2 ** attempt)            # back off on rate limits, then retry the same deployment
                    continue
                break
        raise last

    def complete(self, question: str, messages: list[dict]) -> dict:
        now = self.clock()
        for name in self.ladder():
            if not self.breakers[name].allow(now):
                continue
            try:
                r = self.call(name, messages)
            except FakeAPIError as e:
                self.errors.append((name, e.kind))
                if self.breakers[name].failure(now):
                    self.events.append(f"breaker OPEN for {name} after {e.kind}")
                continue
            if self.breakers[name].opened_at is not None or self.breakers[name].failures:
                self.events.append(f"breaker CLOSED for {name}")
            self.breakers[name].success()
            cost = self.costs.add(name, r["usage"])
            text = r["choices"][0]["message"]["content"]
            self.cache[self.key(question)] = text
            return {"route": name, "model": r["model"], "provider": self.models[name]["provider"], "cost": cost, "text": text, "usage": r["usage"]}
        if self.key(question) in self.cache:
            return {"route": "cache", "model": None, "provider": None, "cost": 0.0, "text": self.cache[self.key(question)], "usage": None}
        return {"route": "safe_message", "model": None, "provider": None, "cost": 0.0, "text": SAFE_MESSAGE, "usage": None}
