"""Replay a day of helpdesk traffic through the router: a primary-provider outage (requests 8-17), a tight daily budget,
and the local small model going down at the end (requests 27-30). Reports routes, breaker events and spend.
Route letters: P primary, F fallback, S small local model, C cached answer, M safe message.
Usage: python simulate_day.py [--requests 30] [--outage 8-17]
"""
from __future__ import annotations

import argparse
import itertools
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app.fake_llm import FakeChatModel  # noqa: E402,F401
from app.pipeline import build_messages  # noqa: E402
from app.retrieve import retrieve  # noqa: E402
from app.router import Router  # noqa: E402

QUESTIONS = ["My VPN keeps dropping when I work from home.", "Outlook says my mailbox is full.",
             "How long does SharePoint access last once approved?", "Teams shows me as offline all day.", "VPN says my certificate expired."]


class FakeClock:
    """Each request is 10 simulated seconds apart, so breaker cooldowns play out without waiting."""
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class ScheduledModel(FakeChatModel):
    """A stand-in deployment that is down (HTTP 500) during the given request numbers. weak=True imitates a small model
    that gives generic advice instead of the knowledge-base steps (used by the quality check of the monitoring mini-lab)."""
    def __init__(self, provider: str, clock: FakeClock, down: range = range(0), weak: bool = False):
        super().__init__(provider, base_ms=0)
        self.clock, self.down, self.weak = clock, down, weak

    def create(self, **kw):
        if int(self.clock.t // 10) in self.down:
            self.calls += 1
            from app.fake_llm import FakeAPIError
            raise FakeAPIError("500")
        r = super().create(**kw)
        if self.weak:
            r["choices"][0]["message"]["content"] = "1. Restart your computer.\n2. If that does not help, raise a ticket."
        return r


def run(requests: int, outage: tuple[int, int], small_outage: tuple[int, int] = (27, 30)) -> dict:
    clock = FakeClock()
    primary = ScheduledModel("openai", clock, range(outage[0], outage[1] + 1))
    small = ScheduledModel("ollama", clock, range(small_outage[0], small_outage[1] + 1))
    router = Router({"primary": primary, "fallback": ScheduledModel("anthropic", clock), "small": small},
                    str(ROOT / "config" / "prices.yaml"), clock=clock, sleep=lambda s: None)
    template = (ROOT / "prompts" / "helpdesk_v2.txt").read_text(encoding="utf-8")
    rows = []
    for i, q in enumerate(itertools.islice(itertools.cycle(QUESTIONS), requests), 1):
        clock.t = i * 10.0
        out = router.complete(q, build_messages(template, q, retrieve(q)))
        rows.append({"n": i, "route": out["route"], "cost": out["cost"], "spent": router.costs.spent})
    return {"rows": rows, "events": router.events, "routes": Counter(r["route"] for r in rows),
            "spent": router.costs.spent, "by_model": router.costs.by_model, "budget": router.costs.daily_usd, "primary_calls": primary.calls}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", type=int, default=30)
    ap.add_argument("--outage", default="8-17", help="request numbers during which the primary provider returns HTTP 500")
    a = ap.parse_args()
    lo, hi = map(int, a.outage.split("-"))
    res = run(a.requests, (lo, hi))
    letter = {"primary": "P", "fallback": "F", "small": "S", "cache": "C", "safe_message": "M"}
    print(" ".join(f"{r['n']}:{letter[r['route']]}" for r in res["rows"]))
    print("routes:", dict(res["routes"]))
    for e in res["events"]:
        print("event:", e)
    print(f"spent ${res['spent']:.5f} of ${res['budget']:.5f} | by model " + ", ".join(f"{k} ${v:.5f}" for k, v in res["by_model"].items()))
    print(f"primary provider was called {res['primary_calls']} times (the open breaker skipped it during the outage)")
