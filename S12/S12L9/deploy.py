"""Deploy (or update) the whole AI API stack for one environment. Safe to run again: existing pieces are reused.

python deploy.py --env dev        writes outputs/dev.json (the state file)
"""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

import aws_env  # noqa: F401
from network import build_network

SIZES = {"dev": dict(itype="t4g.small", min=1, max=2, db="db.t4g.micro", multi_az=False),
         "test": dict(itype="t4g.medium", min=1, max=2, db="db.t4g.small", multi_az=False),
         "prod": dict(itype="m7g.large", min=2, max=6, db="db.m7g.large", multi_az=True)}
CIDRS = {"dev": "10.20.0.0/16", "test": "10.21.0.0/16", "prod": "10.22.0.0/16"}
USER_DATA = "#cloud-config\npackages: [python3.13]\nruncmd:\n  - [bash, -lc, 'aws s3 cp s3://{bucket}/releases/api.tar.gz /opt/ && tar -xzf /opt/api.tar.gz -C /opt && /opt/api/start.sh']\n"


def state_file(env: str) -> Path:
    return Path("outputs") / f"{env}.json"


def ensure_network(env: str, log) -> dict:
    sf = state_file(env)
    if sf.exists():
        net = json.loads(sf.read_text())["network"]
        try:
            boto3.client("ec2").describe_vpcs(VpcIds=[net["vpc"]])
            log(f"network        exists   {net['vpc']}")
            return net
        except ClientError:
            log("network        state file points to a missing VPC: rebuilding")
    net = build_network(env, cidr=CIDRS[env])
    log(f"network        created  {net['vpc']} ({len(net['nat_gateways'])} NAT)")
    return net


def ensure(label: str, exists, create, log):
    try:
        value = exists()
        log(f"{label:<14} exists   {value}")
        return value
    except ClientError:
        value = create()
        log(f"{label:<14} created  {value}")
        return value


def deploy(env: str, log=print) -> dict:
    size, p = SIZES[env], f"paddymaddy-{env}"
    tags = [{"Key": "Environment", "Value": env}, {"Key": "Project", "Value": "paddymaddy-assistant"}]
    s3, sqs, sm, rds, iam, ec2, ssm, asg, cw, sns, elbv2 = (boto3.client(x) for x in (
        "s3", "sqs", "secretsmanager", "rds", "iam", "ec2", "ssm", "autoscaling", "cloudwatch", "sns", "elbv2"))
    net = ensure_network(env, log)

    bucket = f"{p}-assistant-data"

    def make_bucket():
        s3.create_bucket(Bucket=bucket)  # us-east-1: no CreateBucketConfiguration (every other region needs one)
        s3.put_public_access_block(Bucket=bucket, PublicAccessBlockConfiguration={k: True for k in ("BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets")})
        s3.put_bucket_encryption(Bucket=bucket, ServerSideEncryptionConfiguration={"Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "aws:kms"}, "BucketKeyEnabled": True}]})
        s3.put_bucket_tagging(Bucket=bucket, Tagging={"TagSet": tags})
        return bucket
    ensure("s3 bucket", lambda: s3.head_bucket(Bucket=bucket) and bucket, make_bucket, log)

    def make_queues():
        dlq = sqs.create_queue(QueueName=f"{p}-jobs-dlq", Attributes={"SqsManagedSseEnabled": "true"}, tags={t["Key"]: t["Value"] for t in tags})["QueueUrl"]
        arn = sqs.get_queue_attributes(QueueUrl=dlq, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
        return sqs.create_queue(QueueName=f"{p}-jobs", tags={t["Key"]: t["Value"] for t in tags}, Attributes={"SqsManagedSseEnabled": "true",
                                "RedrivePolicy": json.dumps({"deadLetterTargetArn": arn, "maxReceiveCount": "5"})})["QueueUrl"].rsplit("/", 1)[-1]
    ensure("sqs queue", lambda: sqs.get_queue_url(QueueName=f"{p}-jobs")["QueueUrl"].rsplit("/", 1)[-1], make_queues, log)

    secret = f"{p}/llm-api-key"
    ensure("secret", lambda: sm.describe_secret(SecretId=secret)["Name"],
           lambda: sm.create_secret(Name=secret, SecretString=json.dumps({"api_key": "set-me-in-secrets-manager"}), Tags=tags)["Name"], log)

    def make_db():
        rds.create_db_subnet_group(DBSubnetGroupName=f"{p}-db-subnets", DBSubnetGroupDescription="data tier", SubnetIds=net["subnets"]["data"], Tags=tags)
        return rds.create_db_instance(DBInstanceIdentifier=f"{p}-postgres", Engine="postgres", EngineVersion="18.4", DBInstanceClass=size["db"],
                                      AllocatedStorage=50 if env == "prod" else 20, StorageType="gp3", MasterUsername="assistant_admin", ManageMasterUserPassword=True,
                                      DBSubnetGroupName=f"{p}-db-subnets", VpcSecurityGroupIds=[net["security_groups"]["db"]], PubliclyAccessible=False,
                                      StorageEncrypted=True, MultiAZ=size["multi_az"], DeletionProtection=env == "prod",
                                      BackupRetentionPeriod=14 if env == "prod" else 7, Tags=tags)["DBInstance"]["DBInstanceIdentifier"]
    ensure("rds postgres", lambda: rds.describe_db_instances(DBInstanceIdentifier=f"{p}-postgres")["DBInstances"][0]["DBInstanceIdentifier"], make_db, log)

    role = f"{p}-api"

    def make_role():
        iam.create_role(RoleName=role, Tags=tags, AssumeRolePolicyDocument=json.dumps({"Version": "2012-10-17", "Statement": [
            {"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]}))
        iam.put_role_policy(RoleName=role, PolicyName="api-least-privilege", PolicyDocument=json.dumps({"Version": "2012-10-17", "Statement": [
            {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": [f"arn:aws:s3:::{bucket}/*"]},
            {"Effect": "Allow", "Action": ["sqs:SendMessage", "sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:ChangeMessageVisibility"], "Resource": [f"arn:aws:sqs:us-east-1:*:{p}-jobs"]},
            {"Effect": "Allow", "Action": ["secretsmanager:GetSecretValue"], "Resource": [f"arn:aws:secretsmanager:us-east-1:*:secret:{p}/*", "arn:aws:secretsmanager:us-east-1:*:secret:rds!db-*"]}]}))
        iam.attach_role_policy(RoleName=role, PolicyArn="arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore")
        iam.create_instance_profile(InstanceProfileName=role)
        iam.add_role_to_instance_profile(InstanceProfileName=role, RoleName=role)
        return role
    ensure("iam role", lambda: iam.get_role(RoleName=role)["Role"]["RoleName"], make_role, log)

    lt = f"{p}-api-lt"

    def make_lt():
        ami = ssm.get_parameter(Name="/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64")["Parameter"]["Value"]
        return ec2.create_launch_template(LaunchTemplateName=lt, TagSpecifications=[{"ResourceType": "launch-template", "Tags": tags}], LaunchTemplateData={
            "ImageId": ami, "InstanceType": size["itype"], "IamInstanceProfile": {"Name": role}, "SecurityGroupIds": [net["security_groups"]["app"]],
            "MetadataOptions": {"HttpTokens": "required", "HttpEndpoint": "enabled", "HttpPutResponseHopLimit": 1},
            "BlockDeviceMappings": [{"DeviceName": "/dev/xvda", "Ebs": {"VolumeSize": 20, "VolumeType": "gp3", "Encrypted": True}}],
            "UserData": base64.b64encode(USER_DATA.format(bucket=bucket).encode()).decode(),
            "TagSpecifications": [{"ResourceType": "instance", "Tags": tags + [{"Key": "Name", "Value": f"{p}-api"}]}]})["LaunchTemplate"]["LaunchTemplateName"]
    ensure("launch tmpl", lambda: ec2.describe_launch_templates(LaunchTemplateNames=[lt])["LaunchTemplates"][0]["LaunchTemplateName"], make_lt, log)

    group = f"{p}-api-asg"
    tg_arn = elbv2.describe_target_groups(Names=[f"{p}-app-tg"])["TargetGroups"][0]["TargetGroupArn"]

    def asg_exists():
        found = asg.describe_auto_scaling_groups(AutoScalingGroupNames=[group])["AutoScalingGroups"]
        if not found:
            raise ClientError({"Error": {"Code": "NotFound", "Message": group}}, "DescribeAutoScalingGroups")
        return f"{group} ({found[0]['MinSize']}-{found[0]['MaxSize']})"

    def make_asg():
        asg.create_auto_scaling_group(AutoScalingGroupName=group, LaunchTemplate={"LaunchTemplateName": lt, "Version": "$Latest"},
                                      MinSize=size["min"], MaxSize=size["max"], DesiredCapacity=size["min"], VPCZoneIdentifier=",".join(net["subnets"]["app"]),
                                      TargetGroupARNs=[tg_arn], HealthCheckType="ELB", HealthCheckGracePeriod=120,
                                      Tags=[{"Key": t["Key"], "Value": t["Value"], "PropagateAtLaunch": True} for t in tags])
        asg.put_scaling_policy(AutoScalingGroupName=group, PolicyName="cpu-50", PolicyType="TargetTrackingScaling",
                               TargetTrackingConfiguration={"PredefinedMetricSpecification": {"PredefinedMetricType": "ASGAverageCPUUtilization"}, "TargetValue": 50.0})
        return f"{group} ({size['min']}-{size['max']})"
    ensure("autoscaling", asg_exists, make_asg, log)

    topic = sns.create_topic(Name=f"{p}-oncall", Tags=tags)["TopicArn"]           # idempotent by name
    sns.subscribe(TopicArn=topic, Protocol="email", Endpoint="paddy@paddymaddy.com")
    lb_dim = elbv2.describe_load_balancers(Names=[f"{p}-alb"])["LoadBalancers"][0]["LoadBalancerArn"].split(":loadbalancer/")[1]
    alarms = {"alb-5xx": ("HTTPCode_ELB_5XX_Count", "Sum", 10), "target-latency": ("TargetResponseTime", "Average", 2.0),
              "unhealthy-hosts": ("UnHealthyHostCount", "Maximum", 0)}
    for name, (metric, stat, threshold) in alarms.items():                       # put_metric_alarm is idempotent too
        cw.put_metric_alarm(AlarmName=f"{p}-{name}", Namespace="AWS/ApplicationELB", MetricName=metric, Statistic=stat, Period=60,
                            EvaluationPeriods=5, Threshold=threshold, ComparisonOperator="GreaterThanThreshold", AlarmActions=[topic],
                            Dimensions=[{"Name": "LoadBalancer", "Value": lb_dim}], TreatMissingData="notBreaching")
    log(f"alarms         ensured  {len(alarms)} -> {topic.rsplit(':', 1)[-1]}")

    out = {"environment": env, "network": net, "bucket": bucket, "queue": f"{p}-jobs", "db": f"{p}-postgres", "role": role,
           "launch_template": lt, "asg": group, "alarms": [f"{p}-{n}" for n in alarms], "alb_dns": net["alb_dns"]}
    state_file(env).parent.mkdir(exist_ok=True)
    state_file(env).write_text(json.dumps(out, indent=1))
    log(f"done: https://{net['alb_dns']}  (state: {state_file(env)})")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", choices=list(SIZES), default="dev")
    deploy(ap.parse_args().env)
