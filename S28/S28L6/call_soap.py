"""Call the legacy SOAP service with zeep: read the WSDL, inspect the operations, call them, handle a SOAP fault.

    python call_soap.py http://127.0.0.1:8085/ar?wsdl 0001000101
"""
from __future__ import annotations

import sys

from zeep import Client
from zeep.exceptions import Fault
from zeep.helpers import serialize_object


def connect(wsdl_url: str) -> Client:
    return Client(wsdl_url)


def describe(client: Client) -> list[str]:
    out = []
    for service in client.wsdl.services.values():
        for port in service.ports.values():
            for name, op in port.binding._operations.items():
                out.append(f"{service.name}.{port.name}.{name}({op.input.signature(as_output=False)})")
    return out


def fetch(client: Client, custno: str) -> tuple[dict, list[dict]]:
    customer = serialize_object(client.service.GetCustomer(CUSTNO=custno), dict)
    items = serialize_object(client.service.GetOpenItems(CUSTNO=custno), dict) or []
    return customer, items


if __name__ == "__main__":
    wsdl, custno = (sys.argv + ["http://127.0.0.1:8085/ar?wsdl", "0001000101"])[1:3]
    c = connect(wsdl)
    print("\n".join(describe(c)))
    try:
        cust, items = fetch(c, custno)
        print("RAW CUSTOMER:", cust)
        print("RAW ITEMS:", items)
    except Fault as f:
        print("SOAP FAULT:", f.message)
