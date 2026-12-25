"""A small legacy-style SOAP 1.1 service (document/literal) built on the Python standard library + lxml.

It plays the part of an old accounts-receivable system: padded upper-case text, status codes, amounts as strings
with implied decimals, dates as YYYYMMDD. It serves its WSDL at /ar?wsdl and answers GetCustomer / GetOpenItems.
(spyne, the classic Python SOAP server library, does not import on Python 3.12+; a hand-written WSGI app keeps
the demo on current Python.)

Run:  python soap_server.py --port 8085
"""
from __future__ import annotations

import sys
from pathlib import Path
from wsgiref.simple_server import WSGIRequestHandler, make_server

from lxml import etree

NS = "http://legacy.paddymaddy.com/ar/v1"
SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
WSDL = (Path(__file__).parent / "wsdl" / "legacy_ar.wsdl").read_text(encoding="utf-8")

CUSTOMERS = {
    "0001000100": dict(CUSTNM="PADDYMADDY RETAIL (SAMPLE)          ", STATCD="A", CRLMT="000005000000", CURBAL="000003120050",
                       OPENDT="20240304", SAPBP="1000100"),
    "0001000101": dict(CUSTNM="ACME RETAIL (SAMPLE)                ", STATCD="S", CRLMT="000004000000", CURBAL="000004385000",
                       OPENDT="20231120", SAPBP="1000101"),
    "0001000103": dict(CUSTNM="OLD LEDGER TRADERS (SAMPLE)         ", STATCD="C", CRLMT="000000000000", CURBAL="-00000012550",
                       OPENDT="20150112", SAPBP="1000103"),
}
ITEMS = {
    "0001000100": [("INV0091001", "20261115", "000001250000", "OP"), ("INV0091007", "20261205", "000001870050", "OP")],
    "0001000101": [("INV0090877", "20260930", "000002200000", "DS"), ("INV0090954", "20261031", "000001500000", "OP"),
                   ("INV0091012", "20261130", "000000685000", "OP")],
}


def envelope(body: etree._Element) -> bytes:
    env = etree.Element(f"{{{SOAP}}}Envelope", nsmap={"soap": SOAP})
    etree.SubElement(env, f"{{{SOAP}}}Body").append(body)
    return etree.tostring(env, xml_declaration=True, encoding="utf-8")


def fault(code: str, text: str) -> bytes:
    f = etree.Element(f"{{{SOAP}}}Fault")
    etree.SubElement(f, "faultcode").text = f"soap:{code}"
    etree.SubElement(f, "faultstring").text = text
    return envelope(f)


def op_get_customer(custno: str) -> etree._Element:
    if custno not in CUSTOMERS:
        raise LookupError(f"CUSTOMER {custno} NOT ON FILE (RC=0016)")
    out = etree.Element(f"{{{NS}}}GetCustomerResponse", nsmap={None: NS})
    etree.SubElement(out, f"{{{NS}}}CUSTNO").text = custno
    for k, v in CUSTOMERS[custno].items():
        etree.SubElement(out, f"{{{NS}}}{k}").text = v
    return out


def op_get_open_items(custno: str) -> etree._Element:
    if custno not in CUSTOMERS:
        raise LookupError(f"CUSTOMER {custno} NOT ON FILE (RC=0016)")
    out = etree.Element(f"{{{NS}}}GetOpenItemsResponse", nsmap={None: NS})
    for inv, due, amt, dsp in ITEMS.get(custno, []):
        item = etree.SubElement(out, f"{{{NS}}}ITEM")
        for k, v in zip(("INVNO", "DUEDT", "AMTCTS", "DSPCD"), (inv, due, amt, dsp)):
            etree.SubElement(item, f"{{{NS}}}{k}").text = v
    return out


OPS = {"GetCustomer": op_get_customer, "GetOpenItems": op_get_open_items}


def app(environ, start_response):
    if environ["REQUEST_METHOD"] == "GET" and environ.get("QUERY_STRING", "").lower() == "wsdl":
        host = environ.get("HTTP_HOST", "127.0.0.1:8085")
        body = WSDL.replace("http://127.0.0.1:8085/ar", f"http://{host}/ar").encode()
        start_response("200 OK", [("Content-Type", "text/xml; charset=utf-8")])
        return [body]
    if environ["REQUEST_METHOD"] != "POST":
        start_response("405 Method Not Allowed", [("Content-Type", "text/plain")])
        return [b"POST a SOAP envelope, or GET ?wsdl"]
    raw = environ["wsgi.input"].read(int(environ.get("CONTENT_LENGTH") or 0))
    status = "200 OK"
    try:
        doc = etree.fromstring(raw, parser=etree.XMLParser(resolve_entities=False, no_network=True))
        req = doc.find(f"{{{SOAP}}}Body")[0]
        op = etree.QName(req).localname
        custno = req.findtext(f"{{{NS}}}CUSTNO", "").strip().zfill(10)
        body = envelope(OPS[op](custno))
    except LookupError as e:
        status, body = "500 Internal Server Error", fault("Client", str(e))
    except (KeyError, IndexError, TypeError, etree.XMLSyntaxError):
        status, body = "500 Internal Server Error", fault("Client", "MALFORMED REQUEST")
    start_response(status, [("Content-Type", "text/xml; charset=utf-8")])
    return [body]


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8085
    with make_server("127.0.0.1", port, app, handler_class=QuietHandler) as srv:
        print(f"Legacy AR SOAP service on http://127.0.0.1:{port}/ar  (WSDL: /ar?wsdl)", flush=True)
        srv.serve_forever()
