import json
import logging

from paddymaddy_tickets.cli import main
from paddymaddy_tickets.core import triage
from paddymaddy_tickets.log import JsonFormatter


def test_triage_rules():
    assert triage("VPN down for all users").queue == "network"
    assert triage("VPN down for all users").priority == 2
    assert triage("Printer jam", vip=True).priority == 2
    assert triage("Cannot find the cafeteria menu").queue == "general"


def test_cli_prints_result(capsys):
    assert main(["Password locked after MFA reset", "--vip"]) == 0
    assert capsys.readouterr().out.strip() == "queue=access priority=2"


def test_json_log_line_has_extra_fields():
    rec = logging.LogRecord("t", logging.INFO, "", 0, "triaged", (), None)
    rec.queue = "network"
    data = json.loads(JsonFormatter().format(rec))
    assert data["msg"] == "triaged" and data["queue"] == "network" and data["level"] == "INFO"
