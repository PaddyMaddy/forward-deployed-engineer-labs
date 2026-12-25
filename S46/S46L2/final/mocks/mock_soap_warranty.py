"""Local mock of a legacy SOAP 1.1 warranty service (see warranty.wsdl).   uvicorn mocks.mock_soap_warranty:app --port 9973"""
from __future__ import annotations

import xml.etree.ElementTree as ET

from fastapi import FastAPI, Request, Response

app = FastAPI(title="Legacy warranty SOAP service (mock)")
NS = {"soap": "http://schemas.xmlsoap.org/soap/envelope/", "w": "urn:paddymaddy:warranty"}
WARRANTIES = {"SN-ACME-0042": ("ACTIVE", "2027-03-31", "Checkout scanner X2"), "SN-ACME-0099": ("EXPIRED", "2025-12-31", "Receipt printer P7"),
              "SN-NP-1001": ("ACTIVE", "2028-01-15", "Warehouse handheld H5")}


def envelope(body: str) -> Response:
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><soap:Envelope xmlns:soap="{NS["soap"]}"><soap:Body>{body}</soap:Body></soap:Envelope>',
                    media_type="text/xml; charset=utf-8")


@app.get("/soap/warranty")
def wsdl():
    from pathlib import Path
    return Response((Path(__file__).parent / "warranty.wsdl").read_text(), media_type="text/xml")


@app.post("/soap/warranty")
async def call(request: Request):
    try:
        serial = ET.fromstring(await request.body()).find(".//w:GetWarranty/w:serialNumber", NS).text
    except (ET.ParseError, AttributeError):
        return envelope('<soap:Fault><faultcode>soap:Client</faultcode><faultstring>Malformed request</faultstring></soap:Fault>')
    if serial not in WARRANTIES:
        return envelope(f'<soap:Fault><faultcode>soap:Client</faultcode><faultstring>Unknown serial number {serial}</faultstring></soap:Fault>')
    s, e, p = WARRANTIES[serial]
    return envelope(f'<w:GetWarrantyResponse xmlns:w="{NS["w"]}"><w:status>{s}</w:status><w:expires>{e}</w:expires><w:product>{p}</w:product></w:GetWarrantyResponse>')
