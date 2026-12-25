"""Characterization test first (same output as the old code), then unit tests the old code could not have."""
import importlib.util
from decimal import Decimal
from pathlib import Path

import invoice_report as new

HERE = Path(__file__).parent


def load_old():
    spec = importlib.util.spec_from_file_location("old_report", HERE.parent / "starter" / "invoice_report.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_same_output_as_before_refactoring(capsys):
    old = load_old().run(str(HERE / "invoices.csv"))
    capsys.readouterr()
    assert new.build_report(new.CsvInvoices(HERE / "invoices.csv")) == old


class FakeRepo:
    def all(self):
        return [new.Invoice("T1", "Paddy", "US-TX", Decimal("100"), "paddy@paddymaddy.com"),
                new.Invoice("T2", "Maddy", "FR", Decimal("50"), "maddy@paddymaddy.com")]


class SpyNotifier:
    def __init__(self):
        self.sent = []

    def send(self, to, message):
        self.sent.append((to, message))


def test_notifications_without_a_mail_server():
    spy = SpyNotifier()
    report = new.build_report(FakeRepo(), spy)
    assert report.splitlines()[-1] == "TOTAL 156.25"
    assert spy.sent == [("paddy@paddymaddy.com", "Your invoice total is 106.25"), ("maddy@paddymaddy.com", "Your invoice total is 50.00")]


def test_new_region_without_touching_build_report(monkeypatch):
    monkeypatch.setitem(new.TAX_RULES, "FR", new.FlatRate(Decimal("0.20")))
    assert new.build_report(FakeRepo()).splitlines()[1] == "T2 Maddy 60.00"
