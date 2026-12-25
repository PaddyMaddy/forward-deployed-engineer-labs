"""Mini-lab service: the router of the cost-monitoring demo with OpenTelemetry traces and metrics for quality, latency, errors and cost.

Metrics (Prometheus names after export):
  gen_ai.client.operation.duration   gen_ai_client_operation_duration_seconds   per route / model, error.type on failures
  gen_ai.client.token.usage          gen_ai_client_token_usage                  input / output tokens
  helpdesk.cost                      helpdesk_cost_USD_total                    USD spent, per model
  helpdesk.requests                  helpdesk_requests_total                    per route (primary, fallback, small, cache, safe_message)
  helpdesk.quality.score             helpdesk_quality_score                     online quality check on a sample of answers (0-1)
"""
from __future__ import annotations

import logging
import re
import time

from opentelemetry import metrics, trace

from app.pipeline import build_messages
from app.retrieve import retrieve

log = logging.getLogger("pm.helpdesk")
tracer = trace.get_tracer("pm.helpdesk", "1.5.0")
meter = metrics.get_meter("pm.helpdesk", "1.5.0")
DURATION = meter.create_histogram("gen_ai.client.operation.duration", unit="s")
TOKENS = meter.create_histogram("gen_ai.client.token.usage", unit="{token}")
COST = meter.create_counter("helpdesk.cost", unit="USD", description="Model spend")
REQUESTS = meter.create_counter("helpdesk.requests", unit="{request}")
QUALITY = meter.create_histogram("helpdesk.quality.score", unit="1", description="Online quality check (sampled)")


def quality(answer: str, kb_texts: list[str]) -> float:
    """Cheap online check: numbered steps that come from a retrieved article score 1; partial 0.5; anything else 0."""
    steps = re.findall(r"(?m)^\d\. .+$", answer)
    if not steps:
        return 0.0
    grounded = sum(any(s in t for t in kb_texts) for s in steps) / len(steps)
    return 1.0 if grounded == 1 else 0.5 if grounded > 0 else 0.0


def handle(router, question: str, template: str, n: int, sample_every: int = 2) -> dict:
    with tracer.start_as_current_span("helpdesk.answer") as root:
        docs = retrieve(question)
        errors_before = len(router.errors)
        t0 = time.perf_counter()
        out = router.complete(question, build_messages(template, question, docs))
        took = time.perf_counter() - t0
        for name, kind in router.errors[errors_before:]:              # every failed provider call counts as an error
            DURATION.record(0.0, {"gen_ai.operation.name": "chat", "app.route": name, "error.type": kind})
        attrs = {"gen_ai.operation.name": "chat", "app.route": out["route"], "gen_ai.request.model": out["model"] or "none"}
        root.set_attributes({**attrs, "app.cost_usd": out["cost"]})
        REQUESTS.add(1, {"app.route": out["route"]})
        if out["usage"]:
            DURATION.record(took, attrs)
            TOKENS.record(out["usage"]["prompt_tokens"], {**attrs, "gen_ai.token.type": "input"})
            TOKENS.record(out["usage"]["completion_tokens"], {**attrs, "gen_ai.token.type": "output"})
            COST.add(out["cost"], {"gen_ai.request.model": out["model"]})
        if n % sample_every == 0:
            q = quality(out["text"], [d["text"] for d in docs])
            QUALITY.record(q, {"app.route": out["route"]})
            root.set_attribute("app.quality", q)
        log.info("answered", extra={"fields": {"route": out["route"], "cost_usd": round(out["cost"], 6)}})
        return out
