"""Fixtures shared by every test file in this folder."""
import threading
import time

import pytest
import uvicorn

import mock_servicenow
from sn_client import ServiceNowClient

PORT = 9150  # a free local port for the mock; change it if something else uses it


@pytest.fixture(scope="session")
def sn_url():
    """Serve the mock ServiceNow on a real local port, once per test run: real HTTP, no PDI needed."""
    server = uvicorn.Server(uvicorn.Config(mock_servicenow.app, host="127.0.0.1", port=PORT, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not server.started:
        if time.monotonic() > deadline or not thread.is_alive():
            pytest.fail(f"mock ServiceNow did not start on port {PORT}")
        time.sleep(0.05)
    yield f"http://127.0.0.1:{PORT}"
    server.should_exit = True
    thread.join(timeout=5)


@pytest.fixture
def client(sn_url):
    """A real client talking to the mock; every test starts from the same sample data."""
    mock_servicenow.reset()
    return ServiceNowClient(sn_url, "paddy.admin", "change-me-locally", sleep=lambda s: None)


@pytest.fixture
def sleeps():
    return []
