"""Send practice traffic through the instrumented pipeline and show what OpenTelemetry captured.

Usage: python run_traffic.py --requests 6                       (spans as JSON lines, logs as JSON lines, then a summary)
       OTEL_EXPORT=otlp python run_traffic.py --requests 200    (to Grafana otel-lgtm / a collector)
       python run_traffic.py --requests 40 --prometheus 9464 --hold 60   (also serve /metrics for Prometheus)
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
from app import otel_setup  # noqa: E402

QUESTIONS = ["My VPN keeps dropping when I work from home.", "Outlook says my mailbox is full.",
             "How long does SharePoint access last once approved?", "Teams shows me as offline all day.", "VPN says my certificate expired."]


def summarize(reader) -> None:
    print("--- metrics captured", flush=True)
    for rm in reader.get_metrics_data().resource_metrics:
        for sm in rm.scope_metrics:
            for m in sm.metrics:
                for dp in m.data.data_points:
                    a = dict(dp.attributes)
                    label = ", ".join(f"{k}={a[k]}" for k in ("gen_ai.token.type", "outcome", "error.type") if k in a)
                    value = f"count={dp.count} sum={round(dp.sum, 3)}" if hasattr(dp, "count") else f"value={dp.value}"
                    print(f"{m.name} [{label or 'all'}] {value}", flush=True)


def main(n: int, prometheus: int | None, hold: int, fail_every: int) -> None:
    from opentelemetry.sdk.metrics.export import InMemoryMetricReader
    summary = InMemoryMetricReader()
    extra = [summary] + ([otel_setup.start_prometheus(prometheus)] if prometheus else [])
    tp, mp, spans, _ = otel_setup.setup(extra_readers=extra)
    from app.fake_llm import FakeChatModel
    from app.observed_llm import answer
    llm = FakeChatModel(fail_on={i: "500" for i in range(fail_every, n + 1, fail_every)} if fail_every else None)
    template = (ROOT / "prompts" / "helpdesk_v2.txt").read_text(encoding="utf-8")
    for q in itertools.islice(itertools.cycle(QUESTIONS), n):
        answer(llm, q, template)
    summarize(summary)
    if prometheus:
        print(f"metrics at http://127.0.0.1:{prometheus}/metrics for {hold} s", flush=True)
        time.sleep(hold)
    tp.shutdown()
    mp.shutdown()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", type=int, default=6)
    ap.add_argument("--prometheus", type=int, help="port for /metrics (Prometheus scrape target)")
    ap.add_argument("--hold", type=int, default=0, help="seconds to keep /metrics up after the traffic")
    ap.add_argument("--fail-every", type=int, default=5, help="make every Nth model call fail with HTTP 500 (0 = never)")
    a = ap.parse_args()
    os.environ.setdefault("OTEL_EXPORT", "console")
    main(a.requests, a.prometheus, a.hold, a.fail_every)
