"""validate_bpmn_xsd.py: download the OMG BPMN 2.0 XSD files once (into ./xsd) and validate .bpmn files against them.

Usage:  python tools/validate_bpmn_xsd.py process/*.bpmn
"""
import sys
import urllib.request
from pathlib import Path

from lxml import etree

BASE = "https://www.omg.org/spec/BPMN/20100501/"
FILES = ["BPMN20.xsd", "Semantic.xsd", "BPMNDI.xsd", "DC.xsd", "DI.xsd"]
XSD = Path("xsd")


def fetch():
    XSD.mkdir(exist_ok=True)
    for name in FILES:
        if not (XSD / name).exists():
            # omg.org (Cloudflare) answers 403 to the default Python-urllib user agent, so name the client
            req = urllib.request.Request(BASE + name, headers={"User-Agent": "Mozilla/5.0 (compatible; validate_bpmn_xsd/1.0)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                (XSD / name).write_bytes(r.read())


if __name__ == "__main__":
    fetch()
    schema = etree.XMLSchema(etree.parse(str(XSD / "BPMN20.xsd")))
    bad = 0
    for p in sys.argv[1:]:
        ok = schema.validate(etree.parse(p))
        print(f"{'VALID  ' if ok else 'INVALID'} {p}")
        for e in schema.error_log:
            print(f"   line {e.line}: {e.message}")
        bad += not ok
    sys.exit(1 if bad else 0)
