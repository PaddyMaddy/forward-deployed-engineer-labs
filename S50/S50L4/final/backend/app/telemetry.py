"""OpenTelemetry for the API and the worker: one trace from the customer's request, through Redis Streams, into the worker.

setup(app): our own ASGI middleware makes one SERVER span per HTTP request with the stable HTTP semantic-convention
            attributes (only the stable opentelemetry-api / -sdk packages); OTLP/HTTP export when OTEL_EXPORTER_OTLP_ENDPOINT
            is set (an OpenTelemetry Collector, which forwards to Grafana Tempo / AWS X-Ray / any OTLP backend).
inject()/extract(): W3C traceparent carried inside the Redis Stream message fields.
"""
from __future__ import annotations

import os

from opentelemetry import propagate
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import SpanKind, Status, StatusCode

PROVIDER: TracerProvider | None = None
EXCLUDED_PATHS = {"/health"}


def provider() -> TracerProvider:
    global PROVIDER
    if PROVIDER is None:
        PROVIDER = TracerProvider(resource=Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", "support-api"),
                                                            "service.version": os.getenv("APP_VERSION", "1.3.0")}))
        if os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
            PROVIDER.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))   # reads the OTEL_EXPORTER_OTLP_* env vars
    return PROVIDER


def tracer():
    return provider().get_tracer("support-platform")


class ServerSpanMiddleware:
    """One SERVER span per HTTP request, named 'METHOD /route/{template}' (low cardinality), continuing the caller's trace.

    Attributes follow the stable HTTP semantic conventions: http.request.method, http.route, http.response.status_code,
    url.path, url.scheme, server.address, server.port, network.protocol.version, user_agent.original, error.type (5xx).
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] in EXCLUDED_PATHS:
            await self.app(scope, receive, send)
            return
        headers = {k.decode("latin-1"): v.decode("latin-1") for k, v in scope.get("headers", [])}
        method = scope["method"]
        attrs = {"http.request.method": method, "url.path": scope["path"], "url.scheme": scope.get("scheme", "http"),
                 "network.protocol.version": scope.get("http_version", "1.1")}
        if scope.get("server"):
            attrs["server.address"], attrs["server.port"] = scope["server"][0], scope["server"][1]
        if "user-agent" in headers:
            attrs["user_agent.original"] = headers["user-agent"]
        with tracer().start_as_current_span(method, context=propagate.extract(headers), kind=SpanKind.SERVER, attributes=attrs) as span:

            async def send_and_record(message):
                if message["type"] == "http.response.start":
                    code = message["status"]
                    span.set_attribute("http.response.status_code", code)
                    if code >= 500:
                        span.set_attribute("error.type", str(code))
                        span.set_status(Status(StatusCode.ERROR))
                await send(message)

            try:
                await self.app(scope, receive, send_and_record)
            except Exception as e:
                span.set_attribute("error.type", type(e).__qualname__)
                raise
            finally:
                route = getattr(scope.get("route"), "path", None)       # FastAPI puts the matched route into the scope
                if route:
                    span.update_name(f"{method} {route}")
                    span.set_attribute("http.route", route)


def setup(app) -> None:
    app.add_middleware(ServerSpanMiddleware)


def inject(fields: dict) -> dict:
    carrier: dict[str, str] = {}
    propagate.inject(carrier)
    return {**fields, **carrier}


def extract(fields: dict):
    return propagate.extract({k: v for k, v in fields.items() if k in ("traceparent", "tracestate")})
