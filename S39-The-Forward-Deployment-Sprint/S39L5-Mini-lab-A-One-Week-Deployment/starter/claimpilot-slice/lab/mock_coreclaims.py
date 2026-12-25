"""Mock CoreClaims ClaimRegistration SOAP service. Same external reference -> same claim number (no duplicates).
`STATE["fail_next"] = n` makes the next n calls return 503, to rehearse outages."""
import xml.etree.ElementTree as ET

from fastapi import FastAPI, Request, Response

NS = {"soap": "http://schemas.xmlsoap.org/soap/envelope/", "cc": "urn:cmh:coreclaims:registration:v3"}
STATE = {"next": 101, "refs": {}, "fail_next": 0, "calls": 0}
app = FastAPI(title="CoreClaims ClaimRegistration (mock)")


def reset():
    STATE.update(next=101, refs={}, fail_next=0, calls=0)


@app.post("/ClaimRegistration")
async def register(request: Request):
    STATE["calls"] += 1
    if STATE["fail_next"] > 0:
        STATE["fail_next"] -= 1
        return Response(status_code=503, content="Service Unavailable")
    root = ET.fromstring(await request.body())
    ref = root.find(".//cc:ExternalReference", NS).text
    existing = ref in STATE["refs"]
    if not existing:
        STATE["refs"][ref] = f"RC2027{STATE['next']:06d}"
        STATE["next"] += 1
    body = (f'<soapenv:Envelope xmlns:soapenv="{NS["soap"]}" xmlns:cc="{NS["cc"]}"><soapenv:Body><cc:RegisterClaimResponse>'
            f'<cc:ClaimNumber>{STATE["refs"][ref]}</cc:ClaimNumber><cc:Existing>{str(existing).lower()}</cc:Existing>'
            f"</cc:RegisterClaimResponse></soapenv:Body></soapenv:Envelope>")
    return Response(content=body, media_type="text/xml")
