import os
from datetime import datetime
from pathlib import Path

import boto3

from budgets import create_budgets, show
from cost_report import aws_costs, azure_costs, report, week_start
from office_hours import apply, should_run
from seed_sample_costs import seed

DATA = Path(__file__).parent.parent / "data"


def test_report_flags_spikes_untagged_spend_and_budget_risk():
    seed()
    text = report(aws_costs("2026-11-16", "2026-11-30") + azure_costs(DATA / "azure-cost-export.csv"), {"dev": 50, "test": 150, "prod": 1200})
    lines = {line.split()[0]: line for line in text.splitlines()[3:7]}
    assert "SPIKE" in lines["test"] and "SPIKE" not in lines["dev"]
    assert "UNTAGGED SPEND" in lines["untagged"]
    assert "ON TRACK TO EXCEED $1200/month" in lines["prod"]
    assert text.splitlines()[-5].split() == ["aws:Amazon", "Bedrock", "130.20"]       # the prod spike is Bedrock


def test_azure_export_is_parsed_by_tag():
    rows = azure_costs(DATA / "azure-cost-export.csv")
    assert {r[2] for r in rows} == {"prod", "dev"} and round(sum(r[4] for r in rows if r[2] == "prod"), 2) == 17.92
    assert week_start("2026-11-30") == "2026-11-30" and week_start("2026-11-29") == "2026-11-23"


def test_budgets_per_environment_with_two_alerts():
    create_budgets("123456789012")
    out = show("123456789012")
    assert len(out) == 3 and "paddymaddy-prod-monthly" in out[2] and "1200 USD  alerts: forecasted > 80%, actual > 100%" in out[2]


def test_office_hours_stops_dev_and_test_but_never_prod():
    seed()
    evening = apply(datetime.fromisoformat("2026-11-30T21:00:00-05:00"))
    assert len(evening["stopped"]) == 2
    states = {i["Tags"][0]["Value"]: i["State"]["Name"] for r in boto3.client("ec2").describe_instances()["Reservations"] for i in r["Instances"]}
    assert states == {"dev": "stopped", "test": "stopped", "prod": "running"}
    assert len(apply(datetime.fromisoformat("2026-12-01T09:00:00-05:00"))["started"]) == 2
    assert not should_run(datetime.fromisoformat("2026-11-29T10:00:00-05:00"))     # Sunday
