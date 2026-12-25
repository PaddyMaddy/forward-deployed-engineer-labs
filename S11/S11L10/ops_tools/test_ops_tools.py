"""The operator tools against a real backend on port 9353."""
import os
import threading
import time
from pathlib import Path

import httpx
import pytest
import uvicorn

PORT = 9353
os.environ["API_BASE_URL"] = f"http://127.0.0.1:{PORT}"
HERE = Path(__file__).parent


@pytest.fixture(scope="module", autouse=True)
def backend():
    from backend.main import app
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    for _ in range(100):
        try:
            httpx.get(f"http://127.0.0.1:{PORT}/api/health", timeout=0.5)
            break
        except httpx.TransportError:
            time.sleep(0.1)
    yield
    srv.should_exit = True


def test_triage_rules_used_by_the_console():
    from triage import classify
    t = classify("Warehouse scanner offline (sample)")
    assert (t.queue, t.priority) == ("Hardware", 3) and t.reasons == ["matched Hardware keywords: scanner"]


def test_console_suggest_and_assign():
    pytest.importorskip("gradio", reason="install requirements.txt (gradio)")
    from backend import tickets
    tickets.reset()
    import console
    assert "Network" in console.suggest("INC0010002")
    msg, rows = console.assign("INC0010002", "Maddy")
    assert msg == "INC0010002 assigned to Maddy" and ["INC0010002", "VPN drops every 10 minutes (sample)", "P2", "Network", "Maddy"] in rows


def test_dashboard_reads_the_api():
    pytest.importorskip("streamlit", reason="install requirements.txt (streamlit)")
    from backend import tickets
    from streamlit.testing.v1 import AppTest
    tickets.reset()
    httpx.post(f"http://127.0.0.1:{PORT}/api/tickets", json={"title": "Assistant could not answer: cafeteria menu", "priority": 4,
                                                             "queue": "Inquiry", "caller": "paddy@paddymaddy.com"})
    at = AppTest.from_file(str(HERE / "dashboard.py")).run(timeout=30)
    assert not at.exception
    assert {m.label: m.value for m in at.metric} == {"Open tickets": "6", "Raised by the assistant": "1", "Unassigned": "4"}
