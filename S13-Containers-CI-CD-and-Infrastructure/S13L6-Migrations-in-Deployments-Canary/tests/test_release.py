import os

import boto3
import pytest
from moto import mock_aws

from release import blue_green, canary, lookup, simulated_metrics, weights
from setup_lb import setup


@pytest.fixture
def lb():
    os.environ.update(AWS_DEFAULT_REGION="us-east-1", AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing")
    os.environ.pop("AWS_ENDPOINT_URL", None)
    with mock_aws():
        setup("prod")
        yield boto3.client("elbv2"), *lookup("prod")


def test_canary_promotes_when_healthy(lb):
    elbv2, listener, blue, green = lb
    log = []
    assert canary(elbv2, listener, blue, green, lambda p: simulated_metrics(p, None), log.append)
    assert [line.split()[1] for line in log[:4]] == ["10%", "25%", "50%", "100%"] and log[-1] == "PROMOTED: green takes 100%"
    assert weights(elbv2, listener) == {"paddymaddy-prod-blue": 0, "paddymaddy-prod-green": 100}


def test_canary_rolls_back_on_slo_breach(lb):
    elbv2, listener, blue, green = lb
    log = []
    assert not canary(elbv2, listener, blue, green, lambda p: simulated_metrics(p, 25), log.append)
    assert log[1].endswith("SLO BREACHED") and log[-1] == "ROLLBACK: 100% back to blue"
    assert weights(elbv2, listener) == {"paddymaddy-prod-blue": 100, "paddymaddy-prod-green": 0}


def test_blue_green_switch_and_instant_rollback(lb):
    elbv2, listener, blue, green = lb
    assert blue_green(elbv2, listener, blue, green, lambda p: simulated_metrics(p, None), lambda m: None)
    assert weights(elbv2, listener)["paddymaddy-prod-green"] == 100
    assert not blue_green(elbv2, listener, blue, green, lambda p: simulated_metrics(p, 100), lambda m: None)
    assert weights(elbv2, listener) == {"paddymaddy-prod-blue": 100, "paddymaddy-prod-green": 0}
