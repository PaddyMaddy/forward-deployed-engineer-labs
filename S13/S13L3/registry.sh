#!/usr/bin/env bash
# Push the image to three registries. Use your own names; log in first.
set -euo pipefail
TAG=1.0.0
# Docker Hub
docker login
docker tag paddymaddy/summary-jobs:$TAG docker.io/paddymaddy/summary-jobs:$TAG
docker push docker.io/paddymaddy/summary-jobs:$TAG
# GitHub Container Registry (token with write:packages, or GITHUB_TOKEN in Actions)
echo "$GHCR_TOKEN" | docker login ghcr.io -u paddymaddy --password-stdin
docker tag paddymaddy/summary-jobs:$TAG ghcr.io/paddymaddy/summary-jobs:$TAG
docker push ghcr.io/paddymaddy/summary-jobs:$TAG
# Amazon ECR (private registry in your AWS account)
ACCOUNT=$(aws sts get-caller-identity --query Account --output text); REGION=us-east-1
REPO=$ACCOUNT.dkr.ecr.$REGION.amazonaws.com/paddymaddy/summary-jobs
aws ecr create-repository --repository-name paddymaddy/summary-jobs --image-scanning-configuration scanOnPush=true \
  --image-tag-mutability IMMUTABLE --region $REGION || true
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $ACCOUNT.dkr.ecr.$REGION.amazonaws.com
docker tag paddymaddy/summary-jobs:$TAG $REPO:$TAG
docker push $REPO:$TAG
