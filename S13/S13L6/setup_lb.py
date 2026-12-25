"""Practice helper: an ALB with blue and green target groups in moto (or your account). python setup_lb.py --env prod"""
from __future__ import annotations

import argparse

import boto3

import aws_env  # noqa: F401
from release import set_weights


def setup(env: str) -> None:
    ec2, elbv2 = boto3.client("ec2"), boto3.client("elbv2")
    vpc = ec2.create_vpc(CidrBlock="10.40.0.0/16")["Vpc"]["VpcId"]
    subnets = [ec2.create_subnet(VpcId=vpc, CidrBlock=f"10.40.{i}.0/24", AvailabilityZone=f"us-east-1{z}")["Subnet"]["SubnetId"] for i, z in ((1, "a"), (2, "b"))]
    lb = elbv2.create_load_balancer(Name=f"paddymaddy-{env}-alb", Subnets=subnets, Scheme="internet-facing", Type="application")["LoadBalancers"][0]
    tg = {c: elbv2.create_target_group(Name=f"paddymaddy-{env}-{c}", Protocol="HTTP", Port=8000, VpcId=vpc, HealthCheckPath="/health")["TargetGroups"][0]["TargetGroupArn"] for c in ("blue", "green")}
    listener = elbv2.create_listener(LoadBalancerArn=lb["LoadBalancerArn"], Protocol="HTTP", Port=80,
                                     DefaultActions=[{"Type": "forward", "TargetGroupArn": tg["blue"]}])["Listeners"][0]["ListenerArn"]
    set_weights(elbv2, listener, tg["blue"], tg["green"], 0)
    print(f"{lb['LoadBalancerName']}: listener on :80 -> blue 100 / green 0")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default="prod")
    setup(ap.parse_args().env)
