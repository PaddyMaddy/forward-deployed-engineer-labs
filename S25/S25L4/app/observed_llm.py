"""The helpdesk pipeline instrumented with the OpenTelemetry GenAI semantic conventions (status: Development).

Spans:   helpdesk.answer (INTERNAL) > retrieval kb (gen_ai.operation.name=retrieval) > chat <model> (CLIENT)
Metrics: gen_ai.client.token.usage {token} (gen_ai.token.type=input|output), gen_ai.client.operation.duration (s),
         helpdesk.requests (counter with outcome), all with gen_ai.provider.name / gen_ai.request.model / error.type
Content (prompts and answers) is NOT recorded by default; it is opt-in (OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT).
"""
from __future__ import annotations

import logging
import os
import time

from opentelemetry import metrics, trace
from opentelemetry.trace import SpanKind, Status, StatusCode

from app.fake_llm import FakeAPIError, FakeChatModel
from app.pipeline import MODEL, build_messages
from app.retrieve import retrieve

log = logging.getLogger("pm.helpdesk")
tracer = trace.get_tracer("pm.helpdesk", "1.4.0")
meter = metrics.get_meter("pm.helpdesk", "1.4.0")
TOKENS = meter.create_histogram("gen_ai.client.token.usage", unit="{token}", description="Tokens used per call")
DURATION = meter.create_histogram("gen_ai.client.operation.duration", unit="s", description="GenAI operation duration")
REQUESTS = meter.create_counter("helpdesk.requests", unit="{request}", description="Answered requests by outcome")
CAPTURE = os.environ.get("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT", "NO_CONTENT").upper()


def chat(llm: FakeChatModel, messages: list[dict], provider: str = "openai", model: str = MODEL) -> dict:
    attrs = {"gen_ai.operation.name": "chat", "gen_ai.provider.name": provider, "gen_ai.request.model": model}
    with tracer.start_as_current_span(f"chat {model}", kind=SpanKind.CLIENT, attributes={
            **attrs, "gen_ai.request.temperature": 0.0, "gen_ai.request.max_tokens": 300, "server.address": "api.example.com", "server.port": 443}) as span:
        if CAPTURE in ("SPAN_ONLY", "SPAN_AND_EVENT"):
            span.set_attribute("gen_ai.input.messages", str(messages))
        t0 = time.perf_counter()
        try:
            r = llm.create(model=model, messages=messages, temperature=0)
        except FakeAPIError as e:
            err = {"gen_ai.provider.name": provider, "gen_ai.request.model": model, "gen_ai.operation.name": "chat",
                   "error.type": str(e.status or "timeout")}
            span.set_attribute("error.type", err["error.type"])
            span.set_status(Status(StatusCode.ERROR, str(e)))
            DURATION.record(time.perf_counter() - t0, err)
            raise
        u = r["usage"]
        span.set_attributes({"gen_ai.response.model": r["model"], "gen_ai.response.id": r["id"],
                             "gen_ai.response.finish_reasons": [c["finish_reason"] for c in r["choices"]],
                             "gen_ai.usage.input_tokens": u["prompt_tokens"], "gen_ai.usage.output_tokens": u["completion_tokens"]})
        DURATION.record(time.perf_counter() - t0, {**attrs, "gen_ai.response.model": r["model"]})
        TOKENS.record(u["prompt_tokens"], {**attrs, "gen_ai.token.type": "input"})
        TOKENS.record(u["completion_tokens"], {**attrs, "gen_ai.token.type": "output"})
        return r


def answer(llm: FakeChatModel, question: str, template: str, user_id: str = "paddy") -> str:
    with tracer.start_as_current_span("helpdesk.answer", attributes={"enduser.pseudo.id": user_id, "app.prompt.version": "v2"}):
        with tracer.start_as_current_span("retrieval kb", attributes={"gen_ai.operation.name": "retrieval", "gen_ai.data_source.id": "kb"}) as rs:
            docs = retrieve(question)
            rs.set_attribute("app.retrieval.ids", [d["id"] for d in docs])
        try:
            r = chat(llm, build_messages(template, question, docs))
        except FakeAPIError as e:
            REQUESTS.add(1, {"outcome": "error", "error.type": str(e.status or "timeout")})
            log.error("llm call failed", extra={"fields": {"event": "llm_error", "error_type": e.kind, "kb_ids": [d["id"] for d in docs]}})
            return "Sorry, the assistant is unavailable. Please raise a ticket in the portal."
        REQUESTS.add(1, {"outcome": "ok"})
        u = r["usage"]
        log.info("answered", extra={"fields": {"event": "answer", "kb_ids": [d["id"] for d in docs], "model": r["model"],
                                               "input_tokens": u["prompt_tokens"], "output_tokens": u["completion_tokens"]}})
        return r["choices"][0]["message"]["content"]
