"""Tracing and metrics for the copilot.

Traces: OpenTelemetry spans (ask > retrieve > generate) with GenAI semantic-convention attributes. When LANGFUSE_PUBLIC_KEY
and LANGFUSE_SECRET_KEY are set they are exported over OTLP/HTTP to Langfuse's OpenTelemetry endpoint
({LANGFUSE_HOST}/api/public/otel/v1/traces, Basic auth). Only document IDs go into spans, never confidential text.
Metrics: Prometheus counters and histograms on /metrics, scraped by Prometheus and shown in Grafana.
"""
from __future__ import annotations

import base64
import os

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import CollectorRegistry, Counter, Histogram

SERVICE = {"service.name": "knowledge-copilot", "service.version": "1.1.0"}


def setup_tracing() -> TracerProvider:
    provider = TracerProvider(resource=Resource.create({**SERVICE, "deployment.environment.name": os.getenv("APP_ENV", "dev")}))
    pk, sk = os.getenv("LANGFUSE_PUBLIC_KEY"), os.getenv("LANGFUSE_SECRET_KEY")
    if pk and sk:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com").rstrip("/")
        token = base64.b64encode(f"{pk}:{sk}".encode()).decode()
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(
            endpoint=f"{host}/api/public/otel/v1/traces", headers={"Authorization": f"Basic {token}"})))
    return provider


class Metrics:
    def __init__(self, registry: CollectorRegistry | None = None):
        self.registry = registry or CollectorRegistry()
        r = self.registry
        self.requests = Counter("copilot_requests", "Ask requests by outcome", ["outcome"], registry=r)
        self.latency = Histogram("copilot_request_duration_seconds", "Ask latency (seconds)",
                                 buckets=(0.05, 0.1, 0.25, 0.5, 1, 2, 3, 5, 8, 13), registry=r)
        self.top_similarity = Histogram("copilot_retrieval_top_similarity", "Best vector similarity per question",
                                        buckets=(0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 0.9), registry=r)
        self.tokens = Counter("copilot_llm_tokens", "LLM tokens (estimated from words)", ["kind"], registry=r)


def estimate_tokens(text: str) -> int:
    return max(1, round(len(text.split()) * 1.3))
