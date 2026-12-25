"""The AWS services behind a small AI document-summary service, created with least privilege and encryption on.

python services.py --env dev      (needs the network from network.py; creates S3, SQS+DLQ, a secret, RDS, IAM role, EC2)
"""
from __future__ import annotations

import argparse
import base64
import json

import boto3

import aws_env  # noqa: F401
from network import build_network

USER_DATA = """#cloud-config
package_update: true
packages: [python3.13, python3.13-pip, git]
runcmd:
  - [bash, -lc, "python3.13 -m pip install boto3 && mkdir -p /opt/summary"]
  - [bash, -lc, "aws s3 cp s3://BUCKET/releases/worker.py /opt/summary/worker.py"]
  - [bash, -lc, "ENV=ENVNAME nohup python3.13 /opt/summary/worker.py --loop > /var/log/summary-worker.out 2>&1 &"]
"""


def least_privilege_policy(bucket: str, queue_arn: str, secret_arns: list[str]) -> dict:
    return {"Version": "2012-10-17", "Statement": [
        {"Sid": "ReadDocsWriteSummaries", "Effect": "Allow", "Action": ["s3:GetObject"], "Resource": [f"arn:aws:s3:::{bucket}/docs/*", f"arn:aws:s3:::{bucket}/releases/*"]},
        {"Sid": "WriteSummaries", "Effect": "Allow", "Action": ["s3:PutObject"], "Resource": [f"arn:aws:s3:::{bucket}/summaries/*"]},
        {"Sid": "ConsumeJobs", "Effect": "Allow", "Action": ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:ChangeMessageVisibility", "sqs:GetQueueAttributes"], "Resource": [queue_arn]},
        {"Sid": "ReadOwnSecrets", "Effect": "Allow", "Action": ["secretsmanager:GetSecretValue"], "Resource": secret_arns},
    ]}


def create_services(env: str, net: dict) -> dict:
    s3, sqs, sm, rds, iam, ec2, ssm, elbv2 = (boto3.client(x) for x in ("s3", "sqs", "secretsmanager", "rds", "iam", "ec2", "ssm", "elbv2"))
    p, prod = f"paddymaddy-{env}", env == "prod"
    tags = [{"Key": "Environment", "Value": env}, {"Key": "Project", "Value": "paddymaddy-assistant"}]

    bucket = f"{p}-summaries"
    s3.create_bucket(Bucket=bucket)  # us-east-1: no CreateBucketConfiguration (every other region needs one)
    s3.put_public_access_block(Bucket=bucket, PublicAccessBlockConfiguration={k: True for k in ("BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets")})
    s3.put_bucket_encryption(Bucket=bucket, ServerSideEncryptionConfiguration={"Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "aws:kms"}, "BucketKeyEnabled": True}]})
    s3.put_bucket_versioning(Bucket=bucket, VersioningConfiguration={"Status": "Enabled"})

    dlq = sqs.create_queue(QueueName=f"{p}-summary-jobs-dlq", Attributes={"SqsManagedSseEnabled": "true", "MessageRetentionPeriod": "1209600"})["QueueUrl"]
    dlq_arn = sqs.get_queue_attributes(QueueUrl=dlq, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    queue = sqs.create_queue(QueueName=f"{p}-summary-jobs", Attributes={"SqsManagedSseEnabled": "true", "VisibilityTimeout": "120",
                             "RedrivePolicy": json.dumps({"deadLetterTargetArn": dlq_arn, "maxReceiveCount": "5"})})["QueueUrl"]
    queue_arn = sqs.get_queue_attributes(QueueUrl=queue, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]

    llm_secret = sm.create_secret(Name=f"{p}/llm-api-key", Description="LLM provider key for the summary service (set the real value in the console or CLI)",
                                  SecretString=json.dumps({"api_key": "set-me-in-secrets-manager"}), Tags=tags)["ARN"]

    rds.create_db_subnet_group(DBSubnetGroupName=f"{p}-db-subnets", DBSubnetGroupDescription="data tier", SubnetIds=net["subnets"]["data"], Tags=tags)
    db = rds.create_db_instance(
        DBInstanceIdentifier=f"{p}-postgres", Engine="postgres", EngineVersion="18.4", DBInstanceClass="db.m7g.large" if prod else "db.t4g.micro",
        AllocatedStorage=20, StorageType="gp3", MasterUsername="summary_admin", ManageMasterUserPassword=True,   # RDS keeps the password in Secrets Manager
        DBSubnetGroupName=f"{p}-db-subnets", VpcSecurityGroupIds=[net["security_groups"]["db"]], PubliclyAccessible=False,
        StorageEncrypted=True, MultiAZ=prod, BackupRetentionPeriod=14 if prod else 7, DeletionProtection=prod, Tags=tags)["DBInstance"]

    role = f"{p}-summary-worker"
    iam.create_role(RoleName=role, AssumeRolePolicyDocument=json.dumps({"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]}), Tags=tags)
    iam.put_role_policy(RoleName=role, PolicyName="summary-worker-least-privilege",
                        PolicyDocument=json.dumps(least_privilege_policy(bucket, queue_arn, [llm_secret, db["MasterUserSecret"]["SecretArn"]])))
    iam.attach_role_policy(RoleName=role, PolicyArn="arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore")    # Session Manager instead of SSH
    iam.create_instance_profile(InstanceProfileName=role)
    iam.add_role_to_instance_profile(InstanceProfileName=role, RoleName=role)

    ami = ssm.get_parameter(Name="/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64")["Parameter"]["Value"]
    inst = ec2.run_instances(
        ImageId=ami, InstanceType="m7g.large" if prod else "t4g.small", MinCount=1, MaxCount=1, SubnetId=net["subnets"]["app"][0],
        SecurityGroupIds=[net["security_groups"]["app"]], IamInstanceProfile={"Name": role},
        MetadataOptions={"HttpTokens": "required", "HttpEndpoint": "enabled", "HttpPutResponseHopLimit": 1},   # IMDSv2 only
        BlockDeviceMappings=[{"DeviceName": "/dev/xvda", "Ebs": {"VolumeSize": 20, "VolumeType": "gp3", "Encrypted": True}}],
        UserData=base64.b64encode(USER_DATA.replace("BUCKET", bucket).replace("ENVNAME", env).encode()).decode(),
        TagSpecifications=[{"ResourceType": "instance", "Tags": tags + [{"Key": "Name", "Value": f"{p}-summary-worker"}]}])["Instances"][0]
    tg_arn = elbv2.describe_target_groups(Names=[f"{p}-app-tg"])["TargetGroups"][0]["TargetGroupArn"]
    elbv2.register_targets(TargetGroupArn=tg_arn, Targets=[{"Id": inst["InstanceId"], "Port": 8000}])

    return {"bucket": bucket, "queue": queue.rsplit("/", 1)[-1], "dlq": dlq.rsplit("/", 1)[-1], "llm_secret": f"{p}/llm-api-key",
            "db": {"id": db["DBInstanceIdentifier"], "engine": f"postgres {db['EngineVersion']}", "class": db["DBInstanceClass"],
                   "public": db["PubliclyAccessible"], "encrypted": db["StorageEncrypted"], "multi_az": db["MultiAZ"],
                   "master_secret": db["MasterUserSecret"]["SecretArn"].split(":")[-1]},
            "role": role, "instance": {"id": inst["InstanceId"], "type": inst["InstanceType"], "ami": ami, "imdsv2": inst["MetadataOptions"]["HttpTokens"]}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", choices=["dev", "test", "prod"], default="dev")
    a = ap.parse_args()
    net = build_network(a.env)
    print(json.dumps(create_services(a.env, net), indent=1))


if __name__ == "__main__":
    main()
