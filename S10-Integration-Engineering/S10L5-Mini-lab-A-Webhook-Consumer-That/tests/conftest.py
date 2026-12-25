"""Real servers on local ports for the tests: the consumer API on 9312 and the mock ServiceNow on 9313."""
import base64
import threading
import time

import httpx
import pytest
import uvicorn

SECRET = "whsec_" + base64.b64encode(b"paddymaddy-practice-only-0123456789").decode()
API, SN = 9312, 9313


def serve(app, port):
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    for _ in range(100):
        try:
            httpx.get(f"http://127.0.0.1:{port}/docs", timeout=0.5)
            return srv
        except httpx.TransportError:
            time.sleep(0.1)
    raise RuntimeError(f"server on {port} did not start")


@pytest.fixture(scope="session")
def servers(tmp_path_factory):
    import os
    os.environ["WEBHOOK_SECRET"] = SECRET
    os.environ["INBOX_DB"] = str(tmp_path_factory.mktemp("db") / "inbox.db")
    import mock_servicenow
    from app.main import app
    a, s = serve(app, API), serve(mock_servicenow.app, SN)
    yield {"api": f"http://127.0.0.1:{API}", "sn": f"http://127.0.0.1:{SN}"}
    a.should_exit = s.should_exit = True


@pytest.fixture
def inbox(tmp_path):
    from app.inbox import Inbox
    return Inbox(tmp_path / "inbox.db", max_attempts=3, base_delay=2)


@pytest.fixture
def notes(servers):
    import mock_servicenow
    from app.effects import ServiceNowNotes
    mock_servicenow.reset()
    return ServiceNowNotes(servers["sn"], mock_servicenow.USER, mock_servicenow.PASSWORD)


def work_notes(number):
    import mock_servicenow
    return next(r["work_notes"] for r in mock_servicenow.DB["incident"].values() if r["number"] == number)
