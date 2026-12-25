# Remote state in S3 with native locking (Terraform 1.10+): no DynamoDB table needed any more.
terraform {
  backend "s3" {
    bucket       = "paddymaddy-terraform-state"
    key          = "assistant/prod/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
