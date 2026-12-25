import sys
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from integrations import mock_payments  # noqa: E402
from mcp_server import claims_tools  # noqa: E402
from servicenow import mock_servicenow  # noqa: E402


def _tc(app, base, auth=None):
    c = TestClient(app, base_url=base)
    if auth:
        c.auth = auth
    return c


@pytest.fixture()
def wired(tmp_path):
    """Wire the MCP tools to in-process mocks: ServiceNow, payments, and the claims facade over legacy + new."""
    import json as _json

    from facade.app import create_app as facade_app
    from legacy.clm1998 import app as legacy_app
    from new_service.claims_status import create_app as new_app
    mock_servicenow.reset()
    mock_payments.reset()
    flags = tmp_path / "flags.json"
    flags.write_text(_json.dumps({"claim_status": {"mode": "legacy", "new_percent": 0}}))
    fac = facade_app(httpx.AsyncClient(transport=httpx.ASGITransport(app=legacy_app), base_url="http://l"),
                     httpx.AsyncClient(transport=httpx.ASGITransport(app=new_app()), base_url="http://n"), flags, tmp_path / "p.jsonl")
    claims_tools.CLIENTS.update(servicenow=_tc(mock_servicenow.app, "http://sn", ("paddy.admin", "change-me-locally")),
                                payments=_tc(mock_payments.app, "http://pay"), facade=_tc(fac, "http://facade"))
    yield mock_servicenow
    claims_tools.CLIENTS.clear()
