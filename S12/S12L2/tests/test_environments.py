from pathlib import Path

import boto3
import pytest

from bootstrap import bootstrap, inventory
from settings import load


def test_each_environment_gets_its_own_named_and_tagged_resources():
    for env in ("dev", "test", "prod"):
        out = bootstrap(env)
        assert out["bucket"] == f"paddymaddy-{env}-artifacts" and out["queue"] == f"paddymaddy-{env}-jobs"
    inv = inventory()
    assert sorted(inv) == ["dev", "prod", "test"]
    assert "paddymaddy-prod-artifacts" in inv["prod"] and not any("prod" in r for r in inv["dev"])


def test_prod_is_protected_and_dev_is_cheap():
    bootstrap("dev")
    bootstrap("prod")
    s3 = boto3.client("s3")
    assert s3.get_bucket_versioning(Bucket="paddymaddy-prod-artifacts").get("Status") == "Enabled"
    assert "Status" not in s3.get_bucket_versioning(Bucket="paddymaddy-dev-artifacts")
    days = lambda b: s3.get_bucket_lifecycle_configuration(Bucket=b)["Rules"][0]["Expiration"]["Days"]
    assert (days("paddymaddy-dev-artifacts"), days("paddymaddy-prod-artifacts")) == (14, 365)
    assert s3.get_public_access_block(Bucket="paddymaddy-dev-artifacts")["PublicAccessBlockConfiguration"]["BlockPublicPolicy"]
    ssm = boto3.client("ssm")
    assert ssm.get_parameter(Name="/paddymaddy/prod/instance_type")["Parameter"]["Value"] == "m7g.large"


def test_settings_refuse_an_unsafe_prod(tmp_path):
    prod = (Path(__file__).parent.parent / "config" / "prod.yaml").read_text()
    (tmp_path / "prod.yaml").write_text(prod.replace("multi_az: true", "multi_az: false"))
    with pytest.raises(ValueError, match="prod must be multi-AZ"):
        load("prod", tmp_path)
