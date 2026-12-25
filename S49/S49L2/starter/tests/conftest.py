import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcp_servers import servicenow_mcp  # noqa: E402
from servicenow import mock_servicenow  # noqa: E402


@pytest.fixture(autouse=True)
def sn():
    mock_servicenow.reset()
    tc = TestClient(mock_servicenow.app, base_url="http://sn.local")
    tc.auth = ("paddy.admin", "change-me-locally")
    servicenow_mcp.HTTP = tc
    yield mock_servicenow
