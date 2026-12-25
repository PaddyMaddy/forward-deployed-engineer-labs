# Terraform Modules, Variables, State and Environments: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Terraform as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Write infrastructure as reusable, validated, tested Terraform modules and run separate environments with safe, locked remote state.

## What's inside
| Folder / file | What it is |
|---|---|
| `terraform/modules/` | network and storage modules (with a terraform test) |
| `terraform/envs/` | dev and prod roots: same code, different values and state |
| `terraform/bootstrap/` | The state bucket |
| `Makefile` | Command shortcuts |
| `tests/` | Offline checks with pytest |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Infrastructure as Code with Terraform" (IaC theory)
- The lecture "A VPC with Subnets, Security Groups and a Load Balancer" (the same network built with boto3)
- Terraform installed; an AWS account for init/plan/apply

## Setup
1. Install Terraform 1.14 or newer (or OpenTofu) and configure AWS credentials (SSO profile).
2. Change the state bucket name in bootstrap/main.tf and both backend.tf files to a globally unique name.

## Steps (same order as the video)
1. Read the network module, then the storage module.
2. Create the state bucket (bootstrap).
3. Run `terraform test` in modules/network.
4. init, fmt, validate, plan and apply dev.
5. Look at the state in S3 and with `terraform state`.
6. Plan prod and compare.
7. Destroy dev when done.

## Expected output
```
$ terraform apply      (terraform/bootstrap)
Plan: 3 to add, 0 to change, 0 to destroy.
aws_s3_bucket.state: Creation complete after 0s [id=paddymaddy-terraform-state]
aws_s3_bucket_public_access_block.state: Creation complete after 0s [id=paddymaddy-terraform-state]
aws_s3_bucket_versioning.state: Creation complete after 1s [id=paddymaddy-terraform-state]
Apply complete! Resources: 3 added, 0 changed, 0 destroyed.

$ terraform test      (terraform/modules/network)
tests/network.tftest.hcl... in progress
  run "three_tiers_in_two_azs"... pass
  run "prod_has_a_nat_per_az"... pass
  run "rejects_an_unknown_environment"... pass
tests/network.tftest.hcl... tearing down
tests/network.tftest.hcl... pass

Success! 3 passed, 0 failed.

$ terraform fmt -check -recursive ../.. && terraform validate      (terraform/envs/dev)
Success! The configuration is valid.

$ terraform plan -out=tfplan
  # module.data_bucket.aws_s3_bucket.this will be created
  + resource "aws_s3_bucket" "this" {
      + bucket                      = "paddymaddy-dev-assistant-data"
      + force_destroy               = true
      + region                      = "us-east-1"
      + tags_all                    = {
          + "Environment" = "dev"
          + "ManagedBy"   = "terraform"
          + "Project"     = "paddymaddy-assistant"
        }
      ...
  # module.network.aws_subnet.this["app-0"] will be created
  + resource "aws_subnet" "this" {
      + availability_zone                              = "us-east-1a"
      + cidr_block                                     = "10.20.32.0/20"
      ...
Plan: 25 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + data_bucket = "paddymaddy-dev-assistant-data"
  + subnet_ids  = {
      + app    = [
          + (known after apply),
          + (known after apply),
        ]
      ...
  + vpc_id      = (known after apply)

Saved the plan to: tfplan

$ terraform apply tfplan
Apply complete! Resources: 25 added, 0 changed, 0 destroyed.

$ terraform state show 'module.network.aws_subnet.this["data-0"]'
resource "aws_subnet" "this" {
    availability_zone                              = "us-east-1a"
    cidr_block                                     = "10.20.64.0/20"
    ...

$ terraform plan      (terraform/envs/prod)
Plan: 27 to add, 0 to change, 0 to destroy.

$ pytest -q
6 passed
(Run against moto_server, a local AWS emulator: the commands are the same for a real account.)
```

## Troubleshooting
- Error: Backend initialization required -> Run `terraform init` after changing backend.tf (add -migrate-state when moving existing state)
- Error acquiring the state lock -> Someone else is applying (or a run crashed): wait, or `terraform force-unlock <ID>` only when you are sure nobody is running
- BucketAlreadyExists -> S3 names are global: pick your own state and data bucket names
- Warning: dynamodb_table is deprecated -> Use use_lockfile = true (S3 native locking, Terraform 1.10+) and remove the DynamoDB table

## Try it yourself
- Add an `app` module with the ALB and Auto Scaling group from the lecture "Design and Deploy Infrastructure for a Production AI API".
- Run `terraform plan` in CI on every pull request and post the plan as a comment.
- Import the boto3-created VPC from the lecture "A VPC with Subnets, Security Groups and a Load Balancer" with an import block.

## What this lab covers
Write infrastructure as reusable, validated, tested Terraform modules and run separate environments with safe, locked remote state.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. State bucket (once per account)
2. Module test (no AWS calls: mocked provider)
3. dev
4. prod
5. Clean up dev
6. Offline checks
7. Practice without an AWS account (moto_server, a local AWS emulator)
8. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- S3 console view

See `CHANGES.md` for what was corrected compared with the first version of these files.
