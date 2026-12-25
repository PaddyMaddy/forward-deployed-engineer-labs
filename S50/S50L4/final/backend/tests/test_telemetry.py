import sys
from pathlib import Path

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind

from app import telemetry

ROOT = Path(__file__).resolve().parents[2]
EXPORTER = InMemorySpanExporter()
telemetry.PROVIDER = TracerProvider()
telemetry.PROVIDER.add_span_processor(SimpleSpanProcessor(EXPORTER))


def test_one_trace_from_request_through_redis_to_worker(env):
    from app.workflows import process_once
    c, engine, r = env
    EXPORTER.clear()
    cid = c.post("/conversations", json={"customer_email": "paddy@paddymaddy.com"}).json()["id"]
    c.post(f"/conversations/{cid}/messages", json={"text": "I want a refund for PM-ORD-1001"})
    process_once(r, engine)
    spans = {s.name: s for s in EXPORTER.get_finished_spans()}
    server = spans["POST /conversations/{cid}/messages"]
    pub, proc = spans["support:workflows publish"], spans["support:workflows process"]
    assert pub.context.trace_id == server.context.trace_id == proc.context.trace_id
    assert proc.parent.span_id == pub.context.span_id and proc.attributes["app.outcome"] == "Refund"
    assert server.kind == SpanKind.SERVER and server.attributes["http.request.method"] == "POST"
    assert server.attributes["http.route"] == "/conversations/{cid}/messages" and server.attributes["http.response.status_code"] < 400


def test_health_is_not_traced(env):
    c, _, _ = env
    EXPORTER.clear()
    assert c.get("/health").status_code == 200 and EXPORTER.get_finished_spans() == ()


def test_rag_span_records_citations(env):
    c, _, _ = env
    EXPORTER.clear()
    cid = c.post("/conversations", json={"customer_email": "paddy@paddymaddy.com"}).json()["id"]
    c.post(f"/conversations/{cid}/messages", json={"text": "How long do refunds take?"})
    rag = [s for s in EXPORTER.get_finished_spans() if s.name == "rag.answer"][0]
    assert rag.attributes["rag.found"] is True and list(rag.attributes["rag.citations"]) == ["returns-refunds"]


def test_slo_report_finds_the_bad_hour():
    sys.path.insert(0, str(ROOT / "scripts"))
    import slo_report
    out = slo_report.main(str(ROOT / "data" / "requests-sample.csv"))
    assert out["availability_sli"] < 0.995 and out["page_alert_first_fired"].startswith("14:")
