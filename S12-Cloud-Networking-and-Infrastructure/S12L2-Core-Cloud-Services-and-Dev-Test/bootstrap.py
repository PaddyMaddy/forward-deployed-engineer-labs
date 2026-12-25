"""Create the shared building blocks of one environment, every resource named and tagged the same way.

python bootstrap.py --env dev            (moto when AWS_ENDPOINT_URL points at moto_server; real AWS with USE_REAL_AWS=1)
python bootstrap.py --inventory          list everything tagged Project=paddymaddy-assistant, by environment
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict

import boto3

import aws_env  # noqa: F401  (sets region and, for moto, dummy credentials)
from settings import load


def bootstrap(env: str) -> dict[str, str]:
    s = load(env)
    tags = s.tags()
    tag_list = [{"Key": k, "Value": v} for k, v in tags.items()]
    s3, sqs, ssm = boto3.client("s3"), boto3.client("sqs"), boto3.client("ssm")

    bucket = s.name("artifacts")
    s3.create_bucket(Bucket=bucket, **({} if s.region == "us-east-1" else {"CreateBucketConfiguration": {"LocationConstraint": s.region}}))
    s3.put_bucket_tagging(Bucket=bucket, Tagging={"TagSet": tag_list})
    s3.put_public_access_block(Bucket=bucket, PublicAccessBlockConfiguration={
        "BlockPublicAcls": True, "IgnorePublicAcls": True, "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
    s3.put_bucket_lifecycle_configuration(Bucket=bucket, LifecycleConfiguration={"Rules": [{
        "ID": "expire-old-artifacts", "Status": "Enabled", "Filter": {"Prefix": ""}, "Expiration": {"Days": s.artifact_retention_days}}]})
    if s.environment == "prod":
        s3.put_bucket_versioning(Bucket=bucket, VersioningConfiguration={"Status": "Enabled"})

    queue_url = sqs.create_queue(QueueName=s.name("jobs"), tags=tags)["QueueUrl"]

    for key, value in {"instance_type": s.instance_type, "min_instances": str(s.min_instances), "max_instances": str(s.max_instances),
                       "log_retention_days": str(s.log_retention_days)}.items():
        ssm.put_parameter(Name=f"/paddymaddy/{s.environment}/{key}", Value=value, Type="String", Overwrite=True)
    ssm.add_tags_to_resource(ResourceType="Parameter", ResourceId=f"/paddymaddy/{s.environment}/instance_type", Tags=tag_list)
    return {"bucket": bucket, "queue": queue_url.rsplit("/", 1)[-1], "parameters": f"/paddymaddy/{s.environment}/*"}


def inventory() -> dict[str, list[str]]:
    tagging = boto3.client("resourcegroupstaggingapi")
    out: dict[str, list[str]] = defaultdict(list)
    for page in tagging.get_paginator("get_resources").paginate(TagFilters=[{"Key": "Project", "Values": ["paddymaddy-assistant"]}]):
        for r in page["ResourceTagMappingList"]:
            env = next((t["Value"] for t in r["Tags"] if t["Key"] == "Environment"), "untagged")
            out[env].append(r["ResourceARN"].split(":", 5)[-1])
    return {k: sorted(v) for k, v in sorted(out.items())}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", choices=["dev", "test", "prod"])
    ap.add_argument("--inventory", action="store_true")
    a = ap.parse_args()
    if a.env:
        print(json.dumps({a.env: bootstrap(a.env)}, indent=1))
    if a.inventory:
        print(json.dumps(inventory(), indent=1))


if __name__ == "__main__":
    main()
