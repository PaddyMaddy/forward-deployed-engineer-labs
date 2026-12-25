import json
import logging
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app import otel_setup  # noqa: E402

TP, MP, SPANS, READERS = otel_setup.setup("memory")
from app.fake_llm import FakeChatModel  # noqa: E402
from app.observed_llm import answer  # noqa: E402

TEMPLATE = (ROOT / "prompts" / "helpdesk_v2.txt").read_text(encoding="utf-8")


def test_spans_follow_genai_conventions():
    SPANS.clear()
    answer(FakeChatModel(base_ms=0), "Outlook says my mailbox is full.", TEMPLATE)
    by_name = {s.name: s for s in SPANS.get_finished_spans()}
    chat = by_name["chat gpt-5.4-mini"]
    assert chat.kind.name == "CLIENT" and chat.attributes["gen_ai.provider.name"] == "openai"
    assert chat.attributes["gen_ai.usage.input_tokens"] > 0 and "gen_ai.input.messages" not in chat.attributes
    assert chat.parent.span_id == by_name["helpdesk.answer"].context.span_id


def test_error_is_recorded_on_span_and_metric():
    SPANS.clear()
    text = answer(FakeChatModel(base_ms=0, fail_on={1: "500"}), "VPN says my certificate expired.", TEMPLATE)
    assert text.startswith("Sorry")
    chat = [s for s in SPANS.get_finished_spans() if s.name.startswith("chat")][0]
    assert chat.status.status_code.name == "ERROR" and chat.attributes["error.type"] == "500"
    names = {m.name for rm in READERS[0].get_metrics_data().resource_metrics for sm in rm.scope_metrics for m in sm.metrics}
    assert {"gen_ai.client.token.usage", "gen_ai.client.operation.duration", "helpdesk.requests"} <= names


def test_json_logs_carry_trace_ids():
    rec = logging.LogRecord("pm", logging.INFO, __file__, 1, "answered", None, None)
    rec.fields = {"event": "answer"}
    doc = json.loads(otel_setup.JsonFormatter().format(rec))
    assert doc["event"] == "answer" and doc["service"] == "pm-helpdesk" and "trace_id" in doc


def test_prometheus_endpoint_serves_genai_metrics():
    import socket
    import subprocess
    import time
    port = next(p for p in range(9652, 9660) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
    proc = subprocess.Popen([sys.executable, str(ROOT / "run_traffic.py"), "--requests", "5", "--prometheus", str(port),
                             "--hold", "6", "--fail-every", "0"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        body = ""
        for _ in range(40):
            time.sleep(0.25)
            try:
                body = urllib.request.urlopen(f"http://127.0.0.1:{port}/metrics", timeout=2).read().decode()
                if "helpdesk_requests_total" in body:
                    break
            except OSError:
                continue
        assert 'gen_ai_client_token_usage_sum{' in body and 'helpdesk_requests_total{' in body
        assert 'gen_ai_client_operation_duration_seconds_bucket{' in body
    finally:
        proc.kill()


def test_dashboard_json_is_valid():
    d = json.loads((ROOT / "grafana" / "helpdesk-dashboard.json").read_text(encoding="utf-8"))
    assert len(d["panels"]) == 4
