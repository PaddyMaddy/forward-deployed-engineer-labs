"""Tracing for LLM calls: one JSON line per call (trace id, step, request, response, tokens, latency, error), keys
redacted. Debug by reading traces, not by guessing; replay a trace to reproduce a bug."""
from __future__ import annotations

import hashlib
import json
import re
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

KEY_SHAPES = re.compile(r"(sk-(?:proj-|ant-)?[A-Za-z0-9_\-]{16,}|AIza[0-9A-Za-z_\-]{30,})")


class Tracer:
    def __init__(self, path: Path = Path("traces") / "calls.jsonl"):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self.trace_id = uuid.uuid4().hex[:12]

    @contextmanager
    def span(self, step: str, request: dict):
        rec = {"trace_id": self.trace_id, "step": step, "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "request": request, "request_hash": hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()[:10]}
        t0 = time.perf_counter()
        try:
            yield rec
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {e}"
            raise
        finally:
            rec["ms"] = round((time.perf_counter() - t0) * 1000, 1)
            line = KEY_SHAPES.sub("[REDACTED]", json.dumps(rec, ensure_ascii=False))
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
