# Terraform on AWS and GitHub Actions Canary Deploys with Rollback: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
They work in bash and in Windows PowerShell. You need Terraform 1.13 or later, actionlint and Python 3.12 or later.
Before the last command, install the backend's packages once: `cd backend`, `python -m venv .venv`, activate it, `pip install -r requirements.txt`, `cd ..`.

## 1. Checks that need no AWS account

```bash
terraform -chdir=infra/terraform fmt -check -recursive
terraform -chdir=infra/terraform init -backend=false
terraform -chdir=infra/terraform validate
actionlint .github/workflows/deploy.yml
python scripts/canary_gate.py data/canary/canary-good.json
python scripts/canary_gate.py data/canary/canary-bad.json
python scripts/canary_gate.py data/canary/canary-early.json
cd backend; pytest -q
```

`init -backend=false` downloads the AWS provider without touching the S3 state bucket, so it needs no AWS account.
To see an exit code: `echo $?` in bash, `$LASTEXITCODE` in PowerShell (the gate exits 0 PROMOTE, 1 ROLLBACK, 2 WAIT).

## 2. AWS (your account)

```bash
terraform -chdir=infra/terraform init
terraform -chdir=infra/terraform validate
terraform -chdir=infra/terraform plan -var-file=prod.tfvars
terraform -chdir=infra/terraform apply -var-file=prod.tfvars
```

`init` here uses the S3 backend in `versions.tf`: create the state bucket (versioning on) first and sign in to your AWS account.
