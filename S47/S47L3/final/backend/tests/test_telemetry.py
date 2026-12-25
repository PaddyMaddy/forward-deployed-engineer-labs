from fastapi.testclient import TestClient
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.main import create_app

H = {"X-User": "paddy@paddymaddy.com", "X-Tenant": "paddymaddy", "X-Groups": "all-staff"}


def test_spans_metrics_and_no_confidential_text():
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    with TestClient(create_app(auth_mode="dev", tracer_provider=provider)) as c:
        c.post("/ask", json={"question": "What is the hotel limit per night in metro cities?"}, headers=H)
        c.post("/ask", json={"question": "What is the pay range for band L4 engineers?"}, headers=H)
        text = c.get("/metrics").text
    spans = exporter.get_finished_spans()
    assert [s.name for s in spans[:3]] == ["retrieve", "generate", "copilot.ask"]
    gen = spans[1].attributes
    assert gen["gen_ai.request.model"] == "extractive-fake" and gen["gen_ai.usage.input_tokens"] > 0
    assert list(gen["app.cited_docs"]) == ["POL-TRV-001"]
    assert all("185,000" not in str(v) for s in spans for v in s.attributes.values())
    assert 'copilot_requests_total{outcome="answered"} 1.0' in text
    assert 'copilot_requests_total{outcome="abstained"} 1.0' in text
    assert "copilot_request_duration_seconds_bucket" in text


def test_slo_rules_reference_real_metrics():
    import json
    from pathlib import Path

    import yaml
    obs = Path(__file__).resolve().parents[2] / "observability"
    rules = yaml.safe_load((obs / "prometheus" / "slo-rules.yml").read_text())
    names = [r.get("alert") for g in rules["groups"] for r in g["rules"] if r.get("alert")]
    assert {"CopilotAvailabilityFastBurn", "CopilotAvailabilitySlowBurn", "CopilotLatencySLOBurn"} <= set(names)
    exprs = " ".join(r["expr"] for g in rules["groups"] for r in g["rules"])
    for metric in ("copilot_requests_total", "copilot_request_duration_seconds_bucket"):
        assert metric in exprs
    dash = json.loads((obs / "grafana" / "dashboards" / "knowledge-copilot-slo.json").read_text())
    assert len(dash["panels"]) == 8
