"""Build a production-style network on AWS: VPC, 3 tiers of subnets in 2 AZs, internet and NAT gateways, route tables,
security groups that only trust each other, and an internet-facing Application Load Balancer.

python network.py --env dev        (one NAT gateway: cheaper)      python network.py --env prod   (one NAT per AZ: resilient)
"""
from __future__ import annotations

import argparse
import json

import boto3

import aws_env  # noqa: F401
from plan import plan_subnets


def tag(name: str, env: str) -> list[dict]:
    return [{"ResourceType": "", "Tags": [{"Key": "Name", "Value": name}, {"Key": "Environment", "Value": env}, {"Key": "Project", "Value": "paddymaddy-assistant"}]}]


def spec(resource_type: str, name: str, env: str) -> list[dict]:
    t = tag(name, env)
    t[0]["ResourceType"] = resource_type
    return t


def build_network(env: str, cidr: str = "10.20.0.0/16", region: str = "us-east-1") -> dict:
    ec2, elbv2 = boto3.client("ec2"), boto3.client("elbv2")
    azs = [f"{region}a", f"{region}b"]
    p = f"paddymaddy-{env}"
    vpc = ec2.create_vpc(CidrBlock=cidr, TagSpecifications=spec("vpc", f"{p}-vpc", env))["Vpc"]["VpcId"]
    ec2.modify_vpc_attribute(VpcId=vpc, EnableDnsHostnames={"Value": True})
    igw = ec2.create_internet_gateway(TagSpecifications=spec("internet-gateway", f"{p}-igw", env))["InternetGateway"]["InternetGatewayId"]
    ec2.attach_internet_gateway(InternetGatewayId=igw, VpcId=vpc)

    subnets: dict[str, list[str]] = {"public": [], "app": [], "data": []}
    for s in plan_subnets(cidr, azs):
        sid = ec2.create_subnet(VpcId=vpc, CidrBlock=s.cidr, AvailabilityZone=s.az,
                                TagSpecifications=spec("subnet", f"{p}-{s.tier}-{s.az[-1]}", env))["Subnet"]["SubnetId"]
        subnets[s.tier].append(sid)

    public_rt = ec2.create_route_table(VpcId=vpc, TagSpecifications=spec("route-table", f"{p}-public-rt", env))["RouteTable"]["RouteTableId"]
    ec2.create_route(RouteTableId=public_rt, DestinationCidrBlock="0.0.0.0/0", GatewayId=igw)
    for sid in subnets["public"]:
        ec2.associate_route_table(RouteTableId=public_rt, SubnetId=sid)

    nat_count = 2 if env == "prod" else 1                           # NAT gateways cost money per hour: one is enough for dev
    nats = []
    for i in range(nat_count):
        eip = ec2.allocate_address(Domain="vpc")["AllocationId"]
        nats.append(ec2.create_nat_gateway(SubnetId=subnets["public"][i], AllocationId=eip,
                                           TagSpecifications=spec("natgateway", f"{p}-nat-{azs[i][-1]}", env))["NatGateway"]["NatGatewayId"])
    for i, sid in enumerate(subnets["app"]):                       # app subnets reach the internet only through NAT
        rt = ec2.create_route_table(VpcId=vpc, TagSpecifications=spec("route-table", f"{p}-app-rt-{azs[i][-1]}", env))["RouteTable"]["RouteTableId"]
        ec2.create_route(RouteTableId=rt, DestinationCidrBlock="0.0.0.0/0", NatGatewayId=nats[min(i, nat_count - 1)])
        ec2.associate_route_table(RouteTableId=rt, SubnetId=sid)
    data_rt = ec2.create_route_table(VpcId=vpc, TagSpecifications=spec("route-table", f"{p}-data-rt", env))["RouteTable"]["RouteTableId"]
    for sid in subnets["data"]:                                     # data subnets: no route out at all
        ec2.associate_route_table(RouteTableId=data_rt, SubnetId=sid)

    def sg(name: str, desc: str) -> str:
        return ec2.create_security_group(GroupName=f"{p}-{name}", Description=desc, VpcId=vpc,
                                         TagSpecifications=spec("security-group", f"{p}-{name}", env))["GroupId"]
    alb_sg, app_sg, db_sg = sg("alb-sg", "Internet to the load balancer"), sg("app-sg", "Load balancer to the app"), sg("db-sg", "App to PostgreSQL")
    ec2.authorize_security_group_ingress(GroupId=alb_sg, IpPermissions=[
        {"IpProtocol": "tcp", "FromPort": port, "ToPort": port, "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTPS/HTTP from anywhere"}]} for port in (80, 443)])
    ec2.authorize_security_group_ingress(GroupId=app_sg, IpPermissions=[
        {"IpProtocol": "tcp", "FromPort": 8000, "ToPort": 8000, "UserIdGroupPairs": [{"GroupId": alb_sg, "Description": "only from the ALB"}]}])
    ec2.authorize_security_group_ingress(GroupId=db_sg, IpPermissions=[
        {"IpProtocol": "tcp", "FromPort": 5432, "ToPort": 5432, "UserIdGroupPairs": [{"GroupId": app_sg, "Description": "only from the app"}]}])

    alb = elbv2.create_load_balancer(Name=f"{p}-alb", Subnets=subnets["public"], SecurityGroups=[alb_sg], Scheme="internet-facing",
                                     Type="application", IpAddressType="ipv4", Tags=[{"Key": "Environment", "Value": env}])["LoadBalancers"][0]
    tg = elbv2.create_target_group(Name=f"{p}-app-tg", Protocol="HTTP", Port=8000, VpcId=vpc, TargetType="instance",
                                   HealthCheckPath="/health", HealthCheckIntervalSeconds=15, HealthyThresholdCount=2, UnhealthyThresholdCount=3,
                                   Matcher={"HttpCode": "200"})["TargetGroups"][0]
    # Production uses an HTTPS:443 listener with an ACM certificate and redirects 80 -> 443 (see README). The emulator has no
    # certificates, so this demo forwards HTTP:80.
    elbv2.create_listener(LoadBalancerArn=alb["LoadBalancerArn"], Protocol="HTTP", Port=80,
                          DefaultActions=[{"Type": "forward", "TargetGroupArn": tg["TargetGroupArn"]}])
    return {"vpc": vpc, "subnets": subnets, "nat_gateways": nats, "security_groups": {"alb": alb_sg, "app": app_sg, "db": db_sg},
            "alb_dns": alb["DNSName"], "target_group": tg["TargetGroupArn"].rsplit(":", 1)[-1]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", choices=["dev", "test", "prod"], default="dev")
    a = ap.parse_args()
    print(json.dumps(build_network(a.env), indent=1))


if __name__ == "__main__":
    main()
