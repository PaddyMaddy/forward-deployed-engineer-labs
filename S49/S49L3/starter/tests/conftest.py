import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import run  # noqa: E402
from mcp_servers import servicenow_mcp  # noqa: E402
from servicenow import mock_ext  # noqa: E402


@pytest.fixture(autouse=True)
def sn():
    run.use_mock()                    # mock ServiceNow (+ change_request) and the in-process change agent
    yield mock_ext.base
