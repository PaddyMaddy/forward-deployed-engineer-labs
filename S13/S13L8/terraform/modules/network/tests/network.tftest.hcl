# terraform test (run from modules/network): plans with a mocked AWS provider, no account needed
mock_provider "aws" {}

variables {
  environment = "dev"
  cidr        = "10.20.0.0/16"
  azs         = ["us-east-1a", "us-east-1b"]
  single_nat  = true
}

run "three_tiers_in_two_azs" {
  command = plan
  assert {
    condition     = length(aws_subnet.this) == 6
    error_message = "expected 6 subnets"
  }
  assert {
    condition     = output.subnet_cidrs["public-0"] == "10.20.0.0/20" && output.subnet_cidrs["data-1"] == "10.20.80.0/20"
    error_message = "subnet plan changed"
  }
  assert {
    condition     = length(aws_nat_gateway.this) == 1
    error_message = "dev uses one NAT gateway"
  }
}

run "prod_has_a_nat_per_az" {
  command = plan
  variables {
    environment = "prod"
    single_nat  = false
  }
  assert {
    condition     = length(aws_nat_gateway.this) == 2
    error_message = "prod needs one NAT gateway per AZ"
  }
}

run "rejects_an_unknown_environment" {
  command = plan
  variables {
    environment = "qa"
  }
  expect_failures = [var.environment]
}
