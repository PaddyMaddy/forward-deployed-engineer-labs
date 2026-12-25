import threading
import time

import uvicorn

import mock_servicenow
import sandbox_check


def test_servicenow_check_against_local_mock(monkeypatch):
    server = uvicorn.Server(uvicorn.Config(mock_servicenow.app, port=8091, log_level="error"))
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    while not server.started:
        time.sleep(0.05)
    monkeypatch.setenv("SN_INSTANCE_URL", "http://127.0.0.1:8091")
    monkeypatch.setenv("SN_USER", "paddy.admin")
    monkeypatch.setenv("SN_PASSWORD", "change-me-locally")
    import httpx
    with httpx.Client() as c:
        line = sandbox_check.check_servicenow(c)
    server.should_exit = True
    assert line.startswith("ServiceNow : OK") and "INC00100" in line


def test_sap_skipped_without_key(monkeypatch):
    monkeypatch.delenv("SAP_API_KEY", raising=False)
    import httpx
    with httpx.Client() as c:
        assert "SKIPPED" in sandbox_check.check_sap(c)
