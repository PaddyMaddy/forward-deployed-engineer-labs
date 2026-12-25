"""OpenTelemetry set-up for the helpdesk service: traces, metrics and trace-correlated JSON logs.

OTEL_EXPORT=console    spans and metrics printed to the terminal (default, no infrastructure)
OTEL_EXPORT=otlp       OTLP/HTTP to a collector or Grafana's otel-lgtm image (OTEL_EXPORTER_OTLP_ENDPOINT, default :4318)
OTEL_EXPORT=memory     kept in memory (tests)
Prometheus: start_prometheus(port) also exposes the metrics at http://127.0.0.1:<port>/metrics for scraping.
"""
from __future__ import annotations

import json
import logging
import os
import sys

from opentelemetry import metrics, trace
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import ConsoleMetricExporter, InMemoryMetricReader, PeriodicExportingMetricReader
from opentelemetry.sdk.metrics.view import ExplicitBucketHistogramAggregation, View
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

RESOURCE = Resource.create({"service.name": "pm-helpdesk", "service.version": "1.4.0", "deployment.environment.name": "lab"})
# Bucket boundaries recommended by the GenAI semantic conventions
TOKEN_BUCKETS = [1, 4, 16, 64, 256, 1024, 4096, 16384, 65536, 262144, 1048576, 4194304, 16777216, 67108864]
DURATION_BUCKETS = [0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.64, 1.28, 2.56, 5.12, 10.24, 20.48, 40.96, 81.92]


class JsonFormatter(logging.Formatter):
    """One JSON object per line, with the active trace and span ids so logs and traces link up in Grafana."""

    def format(self, record: logging.LogRecord) -> str:
        ctx = trace.get_current_span().get_span_context()
        doc = {"ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"), "level": record.levelname, "logger": record.name,
               "msg": record.getMessage(), "service": "pm-helpdesk",
               "trace_id": f"{ctx.trace_id:032x}" if ctx.is_valid else None, "span_id": f"{ctx.span_id:016x}" if ctx.is_valid else None}
        doc.update(getattr(record, "fields", {}))
        return json.dumps(doc)


def setup(mode: str | None = None, extra_readers: list | None = None):
    mode = mode or os.environ.get("OTEL_EXPORT", "console")
    tp = TracerProvider(resource=RESOURCE)
    readers = list(extra_readers or [])
    spans = None
    if mode == "otlp":
        from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        tp.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
        readers.append(PeriodicExportingMetricReader(OTLPMetricExporter(), export_interval_millis=10000))
    elif mode == "memory":
        spans = InMemorySpanExporter()
        tp.add_span_processor(SimpleSpanProcessor(spans))
        readers.append(InMemoryMetricReader())
    else:
        tp.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(formatter=lambda s: s.to_json(indent=None) + "\n")))
    views = [View(instrument_name="gen_ai.client.token.usage", aggregation=ExplicitBucketHistogramAggregation(TOKEN_BUCKETS)),
             View(instrument_name="gen_ai.client.operation.duration", aggregation=ExplicitBucketHistogramAggregation(DURATION_BUCKETS))]
    mp = MeterProvider(resource=RESOURCE, metric_readers=readers, views=views)
    trace.set_tracer_provider(tp)
    metrics.set_meter_provider(mp)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(logging.INFO)
    return tp, mp, spans, readers


def start_prometheus(port: int):
    """A metric reader that serves /metrics in the Prometheus text format (pass it to setup(extra_readers=...))."""
    from opentelemetry.exporter.prometheus import PrometheusMetricReader
    from prometheus_client import start_http_server
    start_http_server(port=port, addr="127.0.0.1")
    return PrometheusMetricReader()
