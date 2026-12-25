"""Parallel run (shadow traffic) for one route: every request is answered by the PRIMARY (the monolith), and the same
request is replayed to the CANDIDATE (the new service) in the background. The two answers are compared and every
comparison is written to a JSON Lines report. Clients only ever see the primary's answer.

Runs as the `comparator` container (compose.yaml), or on its own:
    PRIMARY=http://127.0.0.1:9981 CANDIDATE=http://127.0.0.1:9982 PORT=9983 python parallel_run.py
    GET /__parallel/stats      counts, mismatch rate, latency of both sides
Only safe methods (GET, HEAD) are replayed: never mirror writes to a second system of record.
Standard library only.
"""
from __future__ import annotations

import json
import os
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PRIMARY = os.getenv("PRIMARY", "http://monolith:8080")
CANDIDATE = os.getenv("CANDIDATE", "http://vets-service:8080")
REPORT = os.getenv("REPORT", "/reports/parallel-run.jsonl")
VOLATILE = {"timestamp", "trace"}
_lock = threading.Lock()
STATS = {"requests": 0, "compared": 0, "same": 0, "different": 0, "candidate_errors": 0, "primary_ms": [], "candidate_ms": []}


def fetch(base: str, method: str, path: str, headers: dict, body: bytes | None, timeout: float = 10):
    req = urllib.request.Request(base + path, data=body, method=method, headers=headers)
    start = time.perf_counter()
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        status, rh, data = r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        status, rh, data = e.code, dict(e.headers), e.read()
    return status, rh, data, round((time.perf_counter() - start) * 1000, 1)


def _strip(obj):
    if isinstance(obj, dict):
        return {k: _strip(v) for k, v in obj.items() if k not in VOLATILE}
    if isinstance(obj, list):
        return [_strip(v) for v in obj]
    return obj


def first_difference(a, b, where: str = "$") -> str | None:
    """Path of the first difference between two JSON values, or None when they are equal."""
    if type(a) is not type(b):
        return f"{where}: {json.dumps(a)[:60]} vs {json.dumps(b)[:60]}"
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                return f"{where}.{k}: only in {'primary' if k in a else 'candidate'}"
            d = first_difference(a[k], b[k], f"{where}.{k}")
            if d:
                return d
        return None
    if isinstance(a, list):
        if len(a) != len(b):
            return f"{where}: {len(a)} items vs {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_difference(x, y, f"{where}[{i}]")
            if d:
                return d
        return None
    return None if a == b else f"{where}: {json.dumps(a)[:60]} vs {json.dumps(b)[:60]}"


def compare(p_status: int, p_type: str, p_body: bytes, c_status: int, c_type: str, c_body: bytes) -> tuple[bool, str]:
    if p_status != c_status:
        return False, f"status {p_status} vs {c_status}"
    if p_type.split(";")[0] != c_type.split(";")[0]:
        return False, f"content type {p_type} vs {c_type}"
    if p_type.startswith("application/json"):
        d = first_difference(_strip(json.loads(p_body or b"null")), _strip(json.loads(c_body or b"null")))
        return (d is None), (d or "same")
    return (p_body == c_body), ("same" if p_body == c_body else "body differs")


def shadow(method: str, path: str, headers: dict, p_status: int, p_type: str, p_body: bytes, p_ms: float) -> dict:
    try:
        c_status, c_headers, c_body, c_ms = fetch(CANDIDATE, method, path, headers, None)
        same, why = compare(p_status, p_type, p_body, c_status, c_headers.get("Content-Type", ""), c_body)
    except Exception as e:                                   # the candidate is down or too slow: count, never fail the client
        c_status, c_ms, same, why = 0, None, False, f"candidate error: {type(e).__name__}"
    line = {"time": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), "method": method, "path": path, "primary": p_status, "candidate": c_status,
            "same": same, "why": why, "primary_ms": p_ms, "candidate_ms": c_ms}
    with _lock:
        STATS["compared"] += 1
        STATS["same" if same else "different"] += 1
        STATS["candidate_errors"] += c_status == 0
        STATS["primary_ms"].append(p_ms)
        if c_ms is not None:
            STATS["candidate_ms"].append(c_ms)
        with open(REPORT, "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
    return line


def p95(values: list[float]) -> float | None:
    return sorted(values)[int(0.95 * (len(values) - 1))] if values else None


def stats() -> dict:
    with _lock:
        s = {k: v for k, v in STATS.items() if not k.endswith("_ms")}
        s["mismatch_rate"] = round(s["different"] / s["compared"], 4) if s["compared"] else None
        s["primary_p95_ms"], s["candidate_p95_ms"] = p95(STATS["primary_ms"]), p95(STATS["candidate_ms"])
    return s


class Handler(BaseHTTPRequestHandler):
    def _handle(self):
        if self.path == "/__parallel/stats":
            body = json.dumps(stats()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        fwd = {k: v for k, v in self.headers.items() if k.lower() in ("accept", "accept-language", "content-type", "user-agent")}
        p_status, p_headers, p_body, p_ms = fetch(PRIMARY, self.command, self.path, fwd, body)
        with _lock:
            STATS["requests"] += 1
        self.send_response(p_status)
        for k, v in p_headers.items():
            if k.lower() not in ("transfer-encoding", "connection", "content-length", "date", "server"):
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(p_body)))
        self.end_headers()
        self.wfile.write(p_body)
        if self.command in ("GET", "HEAD"):
            threading.Thread(target=shadow, args=(self.command, self.path, fwd, p_status, p_headers.get("Content-Type", ""), p_body, p_ms),
                             daemon=True).start()

    do_GET = do_HEAD = do_POST = do_PUT = do_DELETE = _handle

    def log_message(self, *args):
        pass


def serve(port: int) -> ThreadingHTTPServer:
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    srv.daemon_threads = True
    return srv


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    print(f"parallel run on :{port}  primary={PRIMARY}  candidate={CANDIDATE}  report={REPORT}", flush=True)
    serve(port).serve_forever()
