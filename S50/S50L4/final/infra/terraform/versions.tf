terraform {
  required_version = ">= 1.13"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.74" } # ECS native CANARY strategy needs a recent 6.x
  }
  backend "s3" {
    bucket       = "paddymaddy-tfstate" # create once, versioning on
    key          = "support-platform/prod.tfstate"
    region       = "us-east-1"
    use_lockfile = true # S3-native state locking (no DynamoDB table needed)
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = { project = "support-platform", owner = "paddymaddy", managed_by = "terraform" }
  }
}
