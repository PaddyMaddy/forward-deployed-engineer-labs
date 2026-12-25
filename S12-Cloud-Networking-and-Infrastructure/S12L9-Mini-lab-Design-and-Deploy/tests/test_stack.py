import os

import boto3
import pytest

from check import check
from deploy import deploy
from destroy import destroy
from estimate import estimate


@pytest.fixture(autouse=True)
def workdir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)          # outputs/<env>.json goes to a temp folder


def test_deploy_is_idempotent():
    first, second = [], []
    deploy("dev", first.append)
    deploy("dev", second.append)
    assert sum("created" in line for line in first) == 8
    assert sum("created" in line for line in second) == 0 and sum("exists" in line for line in second) == 8


def test_all_checks_pass_for_prod_and_a_weak_prod_fails():
    deploy("prod", lambda m: None)
    assert all(ok for _, ok in check("prod"))
    boto3.client("autoscaling").update_auto_scaling_group(AutoScalingGroupName="paddymaddy-prod-api-asg", MinSize=1, DesiredCapacity=1)
    failed = [name for name, ok in check("prod") if not ok]
    assert failed == ["autoscaling: 2 AZs, min 2 (prod)"]


def test_estimate_is_reasonable_and_prod_costs_more():
    dev, prod = estimate("dev"), estimate("prod")
    total = "TOTAL (USD/month, excl. LLM usage, data transfer out, tax)"
    assert 50 < dev[total] < prod[total] < 2000
    assert "RDS db.m7g.large Multi-AZ" in prod


def test_destroy_dev_removes_everything_and_prod_needs_force():
    deploy("dev", lambda m: None)
    destroy("dev", log=lambda m: None)
    assert boto3.client("ec2").describe_vpcs(Filters=[{"Name": "tag:Environment", "Values": ["dev"]}])["Vpcs"] == []
    assert not os.path.exists("outputs/dev.json")
    with pytest.raises(SystemExit, match="refusing"):
        destroy("prod")
