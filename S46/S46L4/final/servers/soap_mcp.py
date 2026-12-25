"""MCP server in front of a legacy SOAP 1.1 warranty service (one operation: GetWarranty).

    python -m servers.soap_mcp
A thin wrapper is often the fastest way to make a legacy service usable by an agent; the SOAP envelope is built by hand
here so you can see it (a SOAP library such as zeep works the same way from the WSDL).
"""
from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from .common import limiter, log_call

NS = {"soap": "http://schemas.xmlsoap.org/soap/envelope/", "w": "urn:paddymaddy:warranty"}


def http_client(transport: httpx.AsyncBaseTransport | None = None) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=transport, timeout=15)


def soap_url() -> str:
    return os.getenv("SOAP_URL", "http://127.0.0.1:9973/soap/warranty")


def build(http: httpx.AsyncClient | None = None) -> MCPServer:
    http = http or http_client()
    rl = limiter("soap_warranty")
    mcp = MCPServer("warranty", instructions="Legacy warranty lookups by device serial number.")

    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=True))
    async def get_warranty(serial_number: str) -> dict:
        """Warranty status, expiry date and product for a device serial number."""
        rl.take()
        body = (f'<soap:Envelope xmlns:soap="{NS["soap"]}" xmlns:w="{NS["w"]}"><soap:Body><w:GetWarranty>'
                f'<w:serialNumber>{escape(serial_number)}</w:serialNumber></w:GetWarranty></soap:Body></soap:Envelope>')
        r = await http.post(soap_url(), content=body, headers={"Content-Type": "text/xml; charset=utf-8", "SOAPAction": "urn:paddymaddy:warranty#GetWarranty"})
        doc = ET.fromstring(r.content)
        fault = doc.find(".//soap:Fault/faultstring", NS)
        log_call("soap_warranty", "get_warranty", {"serial_number": serial_number}, "fault" if fault is not None else str(r.status_code))
        if fault is not None:
            raise ToolError(f"SOAP fault: {fault.text}")
        resp = doc.find(".//w:GetWarrantyResponse", NS)
        return {"serial_number": serial_number, **{c.tag.split('}')[1]: c.text for c in resp}}

    return mcp


if __name__ == "__main__":
    build().run()
