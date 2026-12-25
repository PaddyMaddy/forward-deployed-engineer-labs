"""CoreClaims ClaimRegistration SOAP adapter (TDD IR-03): external reference = ClaimPilot claim id, so a retry after a
timeout returns the existing claim number instead of creating a duplicate.
Production: CoreClaimsClient(httpx2.Client(base_url=settings.coreclaims_url, timeout=20, cert=<mTLS cert from Key Vault>))."""
from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

import httpx2 as httpx

NS = {"soap": "http://schemas.xmlsoap.org/soap/envelope/", "cc": "urn:cmh:coreclaims:registration:v3"}
FIELDS = ["policy_no", "member_id", "patient_name", "admission_date", "discharge_date", "billing_npi", "patient_control_no", "claimed_amount", "type_of_bill"]


class CoreClaimsError(RuntimeError):
    pass


def envelope(external_ref: str, fields: dict) -> str:
    body = "".join(f"<cc:{k}>{escape(str(fields[k]['value'] or ''))}</cc:{k}>" for k in FIELDS)
    return (f'<soapenv:Envelope xmlns:soapenv="{NS["soap"]}" xmlns:cc="{NS["cc"]}"><soapenv:Body><cc:RegisterClaim>'
            f"<cc:ExternalReference>{escape(external_ref)}</cc:ExternalReference>{body}</cc:RegisterClaim></soapenv:Body></soapenv:Envelope>")


class CoreClaimsClient:
    def __init__(self, http: httpx.Client, retries: int = 3, sleep=time.sleep):
        self.http, self.retries, self.sleep = http, retries, sleep

    def register(self, external_ref: str, fields: dict) -> tuple[str, bool]:
        xml = envelope(external_ref, fields)
        for attempt in range(1, self.retries + 1):
            try:
                r = self.http.post("/ClaimRegistration", content=xml, headers={"Content-Type": "text/xml; charset=utf-8", "SOAPAction": "RegisterClaim"})
                if r.status_code == 200:
                    root = ET.fromstring(r.text)
                    no = root.find(".//cc:ClaimNumber", NS).text
                    existing = root.find(".//cc:Existing", NS).text == "true"
                    return no, existing
            except httpx.TransportError:
                pass
            if attempt == self.retries:
                raise CoreClaimsError(f"ClaimRegistration failed after {self.retries} attempts")
            self.sleep(2 * 4 ** (attempt - 1))                                # 2 s, then 8 s
        raise CoreClaimsError("unreachable")
