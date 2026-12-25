# Terraform on AWS and GitHub Actions Canary Deploys with Rollback: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Terraform, AWS, GitHub Actions, OpenTelemetry, Grafana as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Deploy an AI product to AWS with Terraform and GitHub Actions, using canary releases that roll back on technical alarms and on a business metric.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "Streaming Answers and Handoff to Human Agents". Work here. |
| `final/infra/terraform/` | AWS infrastructure |
| `final/.github/workflows/deploy.yml` | CI/CD pipeline |
| `final/scripts/` | Canary gate and the CloudWatch metrics reader |
| `final/data/canary/` | Sample canary metrics |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Streaming Answers and Handoff to Human Agents" (starts from its final/)
- Cloud, IaC, CI/CD
- An AWS account and a GitHub repository for the live part

## Setup
1. Terraform 1.13 or later, actionlint (optional), Python 3.13.
2. For the live part: AWS CLI v2, an AWS account, a GitHub repository with an OIDC deploy role (vars.AWS_DEPLOY_ROLE_ARN).

## Steps (same order as the video)
1. Read the Terraform files in the order above.
2. Run fmt (and validate/plan with an account).
3. Read the workflow and lint it.
4. Try the canary gate on the three samples.
5. Run the tests.

## Expected output
```
$ python scripts/canary_gate.py data/canary/canary-bad.json
ROLLBACK: hand-off rate 19.0% vs baseline 11.0% (answers got worse)
$ pytest -q
12 passed
```

## Troubleshooting
- Unsupported argument canary_configuration -> Upgrade the AWS provider (6.x current); older providers only know ROLLING / CODE_DEPLOY
- Error assuming role in GitHub Actions -> The workflow needs permissions: id-token: write and the role's trust policy must name your repository
- RDS engine version not found -> List versions with `aws rds describe-db-engine-versions --engine postgres`

## Try it yourself
- Switch to strategy LINEAR (20% steps) and compare.
- Add the hand-off rate as a CloudWatch alarm so ECS itself rolls back on it.

## What this lab covers
Deploy an AI product to AWS with Terraform and GitHub Actions, using canary releases that roll back on technical alarms and on a business metric.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Checks that need no AWS account
2. AWS (your account)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Terraform plan -var-file=prod.tfvars needs the client's AWS account and the S3 state bucket
- GitHub Actions run after a merge to main needs a live repository wired to an AWS account
- Deploy job waiting on the production environment approval: same live repository
- AWS console ECS deployments (canary 10 percent, bake 15 minutes) need billed resources in an AWS account
- Bad revision, green 5xx alarm: same AWS account
- Deployment ROLLBACK_SUCCESSFUL: same AWS account

See `CHANGES.md` for what was corrected compared with the first version of these files.
