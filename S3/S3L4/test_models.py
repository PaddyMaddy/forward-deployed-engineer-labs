from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest
from pydantic import ValidationError

from models import Priority, Ticket, TicketEvent, TicketIn, read_tickets, timed


def test_plain_class_rules_and_escalate():
    t = Ticket("INC0010001", "x", Priority.HIGH)
    t.escalate(); t.escalate()
    assert t.priority is Priority.CRITICAL
    with pytest.raises(ValueError):
        Ticket("REQ1", "x", Priority.LOW)


def test_dataclass_is_frozen():
    e = TicketEvent("INC1", "opened")
    with pytest.raises(FrozenInstanceError):
        e.kind = "closed"


def test_pydantic_converts_and_validates():
    t = TicketIn(title="Printer offline", caller_email="maddy@paddymaddy.com", priority=4, tags=["HW ", "hw", ""])
    assert t.priority is Priority.LOW and t.tags == ["hw"]
    with pytest.raises(ValidationError):
        TicketIn(title="Hi", caller_email="maddy@paddymaddy.com")


def test_generator_skips_bad_rows(capsys):
    rows = list(read_tickets(Path(__file__).parent / "data" / "tickets.csv"))
    assert [r.title for r in rows] == ["VPN drops every 10 minutes", "Printer offline on floor 3", "Laptop battery swelling"]
    assert rows[0].tags == ["network", "vpn"]
    assert capsys.readouterr().out.count("skipped row") == 2


def test_timed_reports_even_on_error(capsys):
    with pytest.raises(ZeroDivisionError):
        with timed("boom"):
            1 / 0
    assert "boom:" in capsys.readouterr().out
