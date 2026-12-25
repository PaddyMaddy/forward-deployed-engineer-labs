"""Run the monitored service for a simulated day and serve /metrics; then check the alert rules against it.

Usage: python run_lab.py --port 9464 --hold 120        (Prometheus scrapes it; Grafana shows the dashboard)
       python run_lab.py --port 9653 --check           (no Prometheus needed: evaluates the alert rules locally)
"""
from __future__ import annotations

import argparse
import itertools
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OTEL_EXPORT", "memory")
from app import otel_setup  # noqa: E402

QUESTIONS = ["My VPN keeps dropping when I work from home.", "Outlook says my mailbox is full.",
             "How long does SharePoint access last once approved?", "Teams shows me as offline all day.", "VPN says my certificate expired."]


def run(port: int, requests: int = 30) -> None:
    otel_setup.setup(os.environ["OTEL_EXPORT"], extra_readers=[otel_setup.start_prometheus(port)])
    from app.monitored_service import handle
    from app.router import Router
    from simulate_day import FakeClock, ScheduledModel
    clock = FakeClock()
    router = Router({"primary": ScheduledModel("openai", clock, range(8, 18)), "fallback": ScheduledModel("anthropic", clock),
                     "small": ScheduledModel("ollama", clock, range(27, 31), weak=True)}, str(ROOT / "config" / "prices.yaml"),
                    clock=clock, sleep=lambda s: None)
    template = (ROOT / "prompts" / "helpdesk_v2.txt").read_text(encoding="utf-8")
    for i, q in enumerate(itertools.islice(itertools.cycle(QUESTIONS), requests), 1):
        clock.t = i * 10.0
        handle(router, q, template, i)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=9464)
    ap.add_argument("--hold", type=int, default=0)
    ap.add_argument("--check", action="store_true", help="evaluate alerts/rules.yml thresholds against /metrics")
    a = ap.parse_args()
    run(a.port)
    print(f"served at http://127.0.0.1:{a.port}/metrics", flush=True)
    if a.check:
        import check_alerts
        check_alerts.main(f"http://127.0.0.1:{a.port}/metrics")
    time.sleep(a.hold)
