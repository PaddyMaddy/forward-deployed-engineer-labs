# A Containerized AI App with a CI/CD Deployment Pipeline: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Docker, Docker Compose, Docker Hub/ECR, GitHub Actions; Jenkins and Azure DevOps (overview), Hugging Face Spaces, Render, Terraform as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build the whole path from a commit to production for a containerized AI app, with every safety net a real team expects, and prove it with tests.

## What's inside
| Folder / file | What it is |
|---|---|
| `BRIEF.md` | What to build and how it is judged (start here) |
| `app/, Dockerfile, compose.yaml, pyproject.toml, uv.lock` | The app and its image |
| `.github/workflows/pipeline.yml, scripts/` | The pipeline and its helper scripts |
| `infra/terraform/` | ECR and the GitHub OIDC role |
| `render.yaml` | Staging and production services |
| `tests/` | 14 tests: app and policy checks |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Dockerfiles, Multi-Stage Builds and Runtime Security", "A GitHub Actions Build, Test, Scan and Deploy Pipeline", "Terraform Modules, Variables, State and Environments" and "Deploying an AI App to Render, Railway, Replit and HF Spaces" (this lab joins them)
- Accounts: GitHub, AWS, Render; Docker Desktop and Terraform installed

## Setup
1. Install uv, Docker Desktop and Terraform.
2. Push this folder to your own GitHub repository and replace paddymaddy with your names in the workflow, Terraform and render.yaml.
3. Create the settings and secrets listed in BRIEF.md.

## Steps (same order as the video)
1. Run the local checks.
2. Run the image with Compose.
3. Apply the Terraform.
4. Create the Render services and the GitHub settings.
5. Push to main and approve production.
6. Practise a rollback.

## Expected output
```
$ uv run ruff check .
All checks passed!
$ uv run pytest -q
..............                                                           [100%]
14 passed
$ uvx pip-audit -r requirements.lock.txt --strict
No known vulnerabilities found
$ docker compose up --build -d && docker compose ps
NAME                           SERVICE   STATUS                    PORTS
paddymaddy-summary-api-api-1   api       Up 15 seconds (healthy)   0.0.0.0:8000->8000/tcp
$ curl -s localhost:8000/health
{"status":"ok","version":"local"}
$ terraform plan -out=tfplan      (infra/terraform; run here against moto_server, a local AWS emulator)
  # aws_ecr_lifecycle_policy.api will be created
  # aws_ecr_repository.api will be created
  # aws_iam_openid_connect_provider.github will be created
  # aws_iam_role.ecr_push will be created
  # aws_iam_role_policy.push will be created
Plan: 5 to add, 0 to change, 0 to destroy.
$ terraform apply tfplan
Apply complete! Resources: 5 added, 0 changed, 0 destroyed.
Outputs:
ecr_repository_url = "123456789012.dkr.ecr.us-east-1.amazonaws.com/paddymaddy/summary-api"
role_arn = "arn:aws:iam::123456789012:role/github-actions-ecr-push"
(123456789012 is moto's sample account; yours shows your own account id)
GitHub: test -> scan -> build -> deploy-staging -> deploy-production (after approval)
```

## Troubleshooting
- Render rejects the deploy hook -> Every part of imgURL except the tag must match the service's image URL, and it must be URL-encoded (render_deploy.sh does it)
- denied: installation not allowed to Create organization package (GHCR) -> Give the workflow `packages: write` and link the package to the repository
- AssumeRoleWithWebIdentity AccessDenied -> The trust policy allows only refs/heads/main: runs on other branches cannot push to ECR (by design)
- The image works locally but not on Render -> Bind to 0.0.0.0:8000 and set the service port to 8000 (or read $PORT)
- Re-running an old workflow run is not possible -> GitHub allows a re-run only within 30 days of the first run; after that, start a new run

## Try it yourself
- Add a Jenkins or Azure DevOps version of the pipeline using the files of the lecture "A GitHub Actions Build, Test, Scan and Deploy Pipeline".
- Deploy production to the AWS stack from the lecture "Design and Deploy Infrastructure for a Production AI API" instead of Render.
- Add a nightly job that rebuilds the image to pick up base-image security fixes.

## What this lab covers
Build the whole path from a commit to production for a containerized AI app, with every safety net a real team expects, and prove it with tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Local checks (same as CI)
2. Local container
3. Lint the pipeline (actionlint, pinned by digest)
4. AWS side
5. Ship
6. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- GitHub settings, variable and environment secrets need a live GitHub repository wired to AWS and Render
- Render image-backed services need a Render account with two paid services
- The GitHub Actions run (GHCR/ECR pushes, approval) needs a live repository, AWS and Render
- Opening both Render URLs needs the deployed Render services
- Rollback by re-running a previous Actions run needs the live repository

See `CHANGES.md` for what was corrected compared with the first version of these files.
