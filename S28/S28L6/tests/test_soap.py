"""Start the SOAP service on a free port, call it with zeep, map the data, read the batch file."""
import threading
from datetime import date
from decimal import Decimal
from pathlib import Path
from wsgiref.simple_server import make_server

import pytest
from zeep.exceptions import Fault

import soap_server
from call_soap import connect, describe, fetch
from mapping.fixed_width import parse, trailer_count
from mapping.legacy_mapper import map_customer, money, to_ai_context

HERE = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def wsdl():
    srv = make_server("127.0.0.1", 0, soap_server.app, handler_class=soap_server.QuietHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/ar?wsdl"
    srv.shutdown()


def test_wsdl_operations(wsdl):
    ops = describe(connect(wsdl))
    assert any("GetCustomer(CUSTNO: xsd:string)" in o for o in ops) and len(ops) == 2


def test_call_and_map(wsdl):
    raw, items = fetch(connect(wsdl), "0001000101")
    assert raw["STATCD"] == "S" and len(items) == 3
    c = map_customer(raw, items, date(2026, 11, 30))
    assert c.name == "Acme Retail (sample)" and c.status == "on credit hold"
    assert c.balance == Decimal("43850.00") and c.credit_used_pct == 109
    assert [i.days_overdue for i in c.open_invoices] == [61, 30, 0]
    ctx = to_ai_context(c, "test")
    assert "109% used" in ctx and "INV0090877 due 2026-09-30 amount 22,000.00 disputed" in ctx


def test_soap_fault_for_unknown_customer(wsdl):
    with pytest.raises(Fault, match="NOT ON FILE"):
        fetch(connect(wsdl), "0009999999")


def test_money_rules():
    assert money("-00000012550") == Decimal("-125.50") and money("000000000000") == 0


def test_batch_file_rejects_are_reported():
    res = parse(HERE / "data" / "AR_OPEN_ITEMS.DAT")
    assert len(res.rows) == 5 and res.rejects[0][2] == "non-numeric amount or date"
    assert trailer_count(HERE / "data" / "AR_OPEN_ITEMS.DAT") == len(res.rows) + len(res.rejects)
