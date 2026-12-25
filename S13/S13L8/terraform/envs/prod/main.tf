terraform {
  required_version = ">= 1.14.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.74"
    }
  }
}

provider "aws" {
  region = var.region
  default_tags { # every resource gets these tags without repeating them
    tags = {
      Project     = "paddymaddy-assistant"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

variable "region" {
  type = string
}

variable "environment" {
  type = string
}

variable "cidr" {
  type = string
}

variable "single_nat" {
  type = bool
}

variable "data_retention_days" {
  type = number
}

module "network" {
  source      = "../../modules/network"
  environment = var.environment
  cidr        = var.cidr
  azs         = ["${var.region}a", "${var.region}b"]
  single_nat  = var.single_nat
}

module "data_bucket" {
  source      = "../../modules/storage"
  environment = var.environment
  name        = "assistant-data"
  versioning  = var.environment == "prod"
  expire_days = var.data_retention_days
}

output "vpc_id" {
  value = module.network.vpc_id
}

output "subnet_ids" {
  value = module.network.subnet_ids
}

output "data_bucket" {
  value = module.data_bucket.bucket
}
