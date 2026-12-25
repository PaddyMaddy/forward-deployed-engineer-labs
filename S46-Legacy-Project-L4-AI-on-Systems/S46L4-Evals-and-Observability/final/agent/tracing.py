"""Observability with Langfuse (OpenTelemetry-based SDK).

With LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL set (Langfuse Cloud or self-hosted), traces and
scores go to Langfuse. Without them, the same SDK records spans in memory (local mode), so the instrumentation runs
and is tested on any laptop:  python -m agent.show_trace "Is the scanner SN-ACME-0042 still under warranty?"
"""
from __future__ import annotations

import os
from contextlib import contextmanager

from langfuse import Langfuse
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

_state = {"client": None, "exporter": None, "scores": []}


def mode() -> str:
    return "langfuse" if os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY") else "local"


def client() -> Langfuse:
    if _state["client"] is None:
        if mode() == "langfuse":
            _state["client"] = Langfuse()                       # reads the LANGFUSE_* variables
        else:
            _state["exporter"] = InMemorySpanExporter()
            _state["client"] = Langfuse(public_key="pk" + "-lf-local", secret_key="sk" + "-lf-local", base_url="http://127.0.0.1:9",
                                        span_exporter=_state["exporter"], environment="lab")
    return _state["client"]


@contextmanager
def observe(as_type: str, name: str, **kw):
    with client().start_as_current_observation(as_type=as_type, name=name, **kw) as obs:
        yield obs


def trace_id() -> str | None:
    return client().get_current_trace_id()


def score(trace: str, name: str, value: float, comment: str = "") -> None:
    _state["scores"].append({"trace_id": trace, "name": name, "value": value, "comment": comment})
    if mode() == "langfuse":
        client().create_score(trace_id=trace, name=name, value=value, comment=comment)


def local_spans() -> list:
    client().flush()
    return list(_state["exporter"].get_finished_spans()) if _state["exporter"] else []


def tree(trace: str | None = None) -> str:
    spans = [s for s in local_spans() if trace is None or format(s.context.trace_id, "032x") == trace]
    ids = {s.context.span_id for s in spans}
    by_parent = {}
    for s in spans:
        parent = s.parent.span_id if s.parent and s.parent.span_id in ids else None
        by_parent.setdefault(parent, []).append(s)
    lines = []

    def walk(parent, depth):
        for s in sorted(by_parent.get(parent, []), key=lambda x: x.start_time):
            kind = s.attributes.get("langfuse.observation.type", "span")
            ms = (s.end_time - s.start_time) / 1e6
            lines.append(f"{'  ' * depth}{kind:<10} {s.name:<26} {ms:7.1f} ms")
            walk(s.context.span_id, depth + 1)
    walk(None, 0)
    return "\n".join(lines)
