import boto3
import pytest

from network import build_network
from plan import plan_subnets
from verify import problems


def test_plan_three_tiers_two_azs():
    p = plan_subnets("10.20.0.0/16", ["us-east-1a", "us-east-1b"])
    assert [(s.tier, s.cidr) for s in p] == [("public", "10.20.0.0/20"), ("public", "10.20.16.0/20"), ("app", "10.20.32.0/20"),
                                             ("app", "10.20.48.0/20"), ("data", "10.20.64.0/20"), ("data", "10.20.80.0/20")]
    with pytest.raises(ValueError, match="room for 1"):
        plan_subnets("10.20.0.0/20", ["a", "b"])


def test_dev_has_one_nat_prod_has_two():
    assert len(build_network("dev")["nat_gateways"]) == 1
    assert len(build_network("prod", cidr="10.30.0.0/16")["nat_gateways"]) == 2


def test_network_passes_the_review_rules_and_breaking_one_is_caught():
    out = build_network("dev")
    assert problems(out["vpc"]) == []
    boto3.client("ec2").authorize_security_group_ingress(GroupId=out["security_groups"]["db"], IpPermissions=[
        {"IpProtocol": "tcp", "FromPort": 5432, "ToPort": 5432, "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}])
    assert problems(out["vpc"]) == ["paddymaddy-dev-db-sg allows port 5432 from 0.0.0.0/0"]


def test_alb_target_group_and_listener():
    out = build_network("dev")
    elb = boto3.client("elbv2")
    lb = elb.describe_load_balancers(Names=["paddymaddy-dev-alb"])["LoadBalancers"][0]
    assert lb["Scheme"] == "internet-facing" and len(lb["AvailabilityZones"]) == 2
    tg = elb.describe_target_groups(Names=["paddymaddy-dev-app-tg"])["TargetGroups"][0]
    assert (tg["Port"], tg["HealthCheckPath"]) == (8000, "/health")
    assert elb.describe_listeners(LoadBalancerArn=lb["LoadBalancerArn"])["Listeners"][0]["Port"] == 80
