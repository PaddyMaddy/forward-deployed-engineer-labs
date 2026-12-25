"""Tear an environment down in reverse order. Refuses prod unless --force (and prod RDS keeps a final snapshot).

python destroy.py --env dev
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import boto3

import aws_env  # noqa: F401


def destroy(env: str, force: bool = False, log=print) -> None:
    if env == "prod" and not force:
        sys.exit("refusing to destroy prod without --force")
    sf = Path("outputs") / f"{env}.json"
    st = json.loads(sf.read_text())
    p = f"paddymaddy-{env}"
    asg, ec2, rds, iam, sqs, sm, s3, cw, elbv2 = (boto3.client(x) for x in ("autoscaling", "ec2", "rds", "iam", "sqs", "secretsmanager", "s3", "cloudwatch", "elbv2"))
    cw.delete_alarms(AlarmNames=st["alarms"])
    asg.delete_auto_scaling_group(AutoScalingGroupName=st["asg"], ForceDelete=True)
    ec2.delete_launch_template(LaunchTemplateName=st["launch_template"])
    if env == "prod":
        rds.modify_db_instance(DBInstanceIdentifier=st["db"], DeletionProtection=False, ApplyImmediately=True)
        rds.delete_db_instance(DBInstanceIdentifier=st["db"], SkipFinalSnapshot=False, FinalDBSnapshotIdentifier=f"{p}-final")
    else:
        rds.delete_db_instance(DBInstanceIdentifier=st["db"], SkipFinalSnapshot=True)
    rds.delete_db_subnet_group(DBSubnetGroupName=f"{p}-db-subnets")
    for name in iam.list_role_policies(RoleName=st["role"])["PolicyNames"]:
        iam.delete_role_policy(RoleName=st["role"], PolicyName=name)
    iam.detach_role_policy(RoleName=st["role"], PolicyArn="arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore")
    iam.remove_role_from_instance_profile(InstanceProfileName=st["role"], RoleName=st["role"])
    iam.delete_instance_profile(InstanceProfileName=st["role"])
    iam.delete_role(RoleName=st["role"])
    for q in (f"{p}-jobs", f"{p}-jobs-dlq"):
        sqs.delete_queue(QueueUrl=sqs.get_queue_url(QueueName=q)["QueueUrl"])
    sm.delete_secret(SecretId=f"{p}/llm-api-key", RecoveryWindowInDays=7)
    for v in s3.list_object_versions(Bucket=st["bucket"]).get("Versions", []):
        s3.delete_object(Bucket=st["bucket"], Key=v["Key"], VersionId=v["VersionId"])
    s3.delete_bucket(Bucket=st["bucket"])
    lb = elbv2.describe_load_balancers(Names=[f"{p}-alb"])["LoadBalancers"][0]["LoadBalancerArn"]
    elbv2.delete_load_balancer(LoadBalancerArn=lb)
    elbv2.delete_target_group(TargetGroupArn=elbv2.describe_target_groups(Names=[f"{p}-app-tg"])["TargetGroups"][0]["TargetGroupArn"])
    vpc = st["network"]["vpc"]
    nats = st["network"]["nat_gateways"]
    eips = [a["AllocationId"] for n in ec2.describe_nat_gateways(NatGatewayIds=nats)["NatGateways"]
            for a in n.get("NatGatewayAddresses", []) if a.get("AllocationId")] if nats else []
    for nat in nats:
        ec2.delete_nat_gateway(NatGatewayId=nat)
    if nats:                                                        # an Elastic IP cannot be released while its NAT gateway still holds it
        ec2.get_waiter("nat_gateway_deleted").wait(NatGatewayIds=nats)
    for eip in eips:                                                # only this environment's addresses: prod keeps its own
        ec2.release_address(AllocationId=eip)
    for g in ec2.describe_security_groups(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["SecurityGroups"]:
        if g["GroupName"] != "default" and g["IpPermissions"]:
            ec2.revoke_security_group_ingress(GroupId=g["GroupId"], IpPermissions=g["IpPermissions"])
    for g in ec2.describe_security_groups(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["SecurityGroups"]:
        if g["GroupName"] != "default":
            ec2.delete_security_group(GroupId=g["GroupId"])
    for rt in ec2.describe_route_tables(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["RouteTables"]:
        if any(a.get("Main") for a in rt.get("Associations", [])):
            continue
        for a in rt.get("Associations", []):
            ec2.disassociate_route_table(AssociationId=a["RouteTableAssociationId"])
        ec2.delete_route_table(RouteTableId=rt["RouteTableId"])
    for s in ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["Subnets"]:
        ec2.delete_subnet(SubnetId=s["SubnetId"])
    for igw in ec2.describe_internet_gateways(Filters=[{"Name": "attachment.vpc-id", "Values": [vpc]}])["InternetGateways"]:
        ec2.detach_internet_gateway(InternetGatewayId=igw["InternetGatewayId"], VpcId=vpc)
        ec2.delete_internet_gateway(InternetGatewayId=igw["InternetGatewayId"])
    ec2.delete_vpc(VpcId=vpc)
    sf.unlink()
    log(f"{env} destroyed ({vpc} and everything in it); state file removed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default="dev")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    destroy(a.env, a.force)
