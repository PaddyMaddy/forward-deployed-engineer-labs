"""Replay recorded production-like traffic through the parallel run, then ask the ramp policy what to do.

    python replay.py                 # in-process: legacy, new service and parallel gateway, no ports needed
    HIDE_PAID=1 python replay.py     # the same with release 1.0.0 of the new service (it hid paid invoices)
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

import invoice_service
import legacy_monolith
import parallel_run
from ramp import decide

HERE = Path(__file__).parent


def wire():
    parallel_run.app.state.clients = {
        "legacy": httpx.AsyncClient(transport=httpx.ASGITransport(app=legacy_monolith.app), base_url="http://legacy"),
        "new": httpx.AsyncClient(transport=httpx.ASGITransport(app=invoice_service.app), base_url="http://new")}
    parallel_run.app.state.stats = {"compared": 0, "match": 0, "mismatch": 0, "new_errors": 0, "legacy_ms": [], "new_ms": []}
    parallel_run.OUT.unlink(missing_ok=True)


def main(current_percent: int = 5) -> dict:
    wire()
    c = TestClient(parallel_run.app)
    traffic = [json.loads(x) for x in (HERE / "data" / "traffic.jsonl").read_text().splitlines() if x]
    for t in traffic:
        c.get(t["path"], params=t["params"], headers={"X-User": t["user"]})
    s = parallel_run.app.state.stats
    print(f"replayed {len(traffic)} requests: compared {s['compared']}, match {s['match']}, mismatch {s['mismatch']}, new errors {s['new_errors']}")
    kinds = Counter(d.split(":")[0] for line in parallel_run.OUT.read_text().splitlines() for d in json.loads(line)["diffs"])
    for k, n in kinds.most_common(3):
        example = next(d for line in parallel_run.OUT.read_text().splitlines() for d in json.loads(line)["diffs"] if d.startswith(k))
        print(f"  {n} x {example}")
    nxt, why = decide(s, current_percent)
    print(f"ramp decision (now {current_percent}%): {why}")
    return {"stats": s, "next": nxt}


if __name__ == "__main__":
    main()
