"""Parallel run (shadow traffic): every request for a migrating route goes to BOTH systems; the user gets the
legacy answer (still the system of record), the new answer is only compared and recorded.

    python parallel_run.py --port 8100      (needs legacy :8101 and new :8102, see COMMANDS.md)
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

import httpx
from fastapi import FastAPI, Request, Response

from equivalence import compare

OUT = Path(__file__).parent / "out" / "parallel_run.jsonl"
app = FastAPI(title="Parallel-run gateway")
app.state.upstreams = {"legacy": "http://127.0.0.1:8101", "new": "http://127.0.0.1:8102"}
app.state.clients = {}
app.state.stats = {"compared": 0, "match": 0, "mismatch": 0, "new_errors": 0, "legacy_ms": [], "new_ms": []}
SHADOWED = ("/api/invoices",)


def client(name):
    if name not in app.state.clients:
        app.state.clients[name] = httpx.AsyncClient(base_url=app.state.upstreams[name], timeout=10)
    return app.state.clients[name]


async def timed(name, method, path, params):
    t = time.perf_counter()
    try:
        r = await client(name).request(method, path, params=params)
        return r, (time.perf_counter() - t) * 1000
    except httpx.HTTPError as e:
        return e, (time.perf_counter() - t) * 1000


def record(entry: dict) -> None:
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


@app.get("/_stats")
def stats():
    s = app.state.stats
    return {k: v for k, v in s.items() if not k.endswith("_ms")} | {"match_rate": round(s["match"] / s["compared"] * 100, 2) if s["compared"] else None}


@app.api_route("/{path:path}", methods=["GET"])
async def proxy(path: str, request: Request):
    path = "/" + path
    params = dict(request.query_params)
    if not path.startswith(SHADOWED):
        r, _ = await timed("legacy", "GET", path, params)
        return Response(r.content, r.status_code, {"content-type": r.headers.get("content-type", "application/json"), "X-Served-By": "legacy"})
    (old, old_ms), (new, new_ms) = await asyncio.gather(timed("legacy", "GET", path, params), timed("new", "GET", path, params))
    s = app.state.stats
    s["compared"] += 1
    s["legacy_ms"].append(old_ms)
    s["new_ms"].append(new_ms)
    if isinstance(new, Exception) or new.status_code >= 500:
        s["new_errors"] += 1
        diffs = [f"new service error: {new if isinstance(new, Exception) else new.status_code}"]
    else:
        diffs = compare(old.json(), new.json())
    s["match" if not diffs else "mismatch"] += 1
    record({"path": path, "params": params, "user": request.headers.get("X-User", "anonymous"), "diffs": diffs})
    return Response(old.content, old.status_code, {"content-type": "application/json", "X-Served-By": "legacy", "X-Shadow": "compared"})


if __name__ == "__main__":
    import uvicorn
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8100
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
