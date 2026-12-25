#!/usr/bin/env bash
# Roll a new image out to an environment's Auto Scaling group (the AWS stack of the infrastructure mini-lab):
# 1) record the image in Parameter Store (instances read it at boot), 2) instance refresh, 3) wait.
set -euo pipefail
ENV="$1"; IMAGE="$2"
ASG="paddymaddy-${ENV}-api-asg"
aws ssm put-parameter --name "/paddymaddy/${ENV}/image" --value "$IMAGE" --type String --overwrite
ID=$(aws autoscaling start-instance-refresh --auto-scaling-group-name "$ASG" \
  --preferences '{"MinHealthyPercentage": 100, "MaxHealthyPercentage": 200, "InstanceWarmup": 60, "AutoRollback": true}' \
  --query InstanceRefreshId --output text)
echo "instance refresh $ID started on $ASG"
for i in $(seq 1 60); do
  STATUS=$(aws autoscaling describe-instance-refreshes --auto-scaling-group-name "$ASG" --instance-refresh-ids "$ID" \
    --query "InstanceRefreshes[0].[Status,PercentageComplete]" --output text)
  echo "[$i] $STATUS"
  case "$STATUS" in Successful*) exit 0 ;; Failed*|Cancelled*|RollbackSuccessful*) exit 1 ;; esac
  sleep 20
done
echo "timed out"; exit 1
