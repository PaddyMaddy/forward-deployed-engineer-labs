"""Build the three MCP servers wired to the local mocks inside this process (no ports): used by tests, demos and evals."""
from __future__ import annotations

import httpx

from mocks import mock_sap_odata, mock_servicenow, mock_soap_warranty

from . import sap_mcp, servicenow_mcp, soap_mcp


def transport(app) -> httpx.AsyncBaseTransport:
    return httpx.ASGITransport(app=app)


def servers(reset: bool = True) -> dict:
    if reset:
        mock_servicenow.reset()
    return {"servicenow": servicenow_mcp.build(servicenow_mcp.http_client(transport(mock_servicenow.app))),
            "sap": sap_mcp.build(sap_mcp.http_client(transport(mock_sap_odata.app))),
            "warranty": soap_mcp.build(soap_mcp.http_client(transport(mock_soap_warranty.app)))}
