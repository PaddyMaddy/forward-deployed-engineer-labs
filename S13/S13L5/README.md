# A GitHub Actions Build, Test, Scan and Deploy Pipeline: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GitHub Actions; Jenkins and Azure DevOps (overview) as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Ship every change through the same safe path: tested, scanned, built once, deployed to staging, checked, approved, then production.

## What's inside
| Folder / file | What it is |
|---|---|
| `.github/workflows/ci-cd.yml` | The pipeline |
| `scripts/` | Deploy and smoke-test scripts the pipeline calls |
| `Jenkinsfile, azure-pipelines.yml` | The same pipeline on Jenkins and Azure DevOps |
| `app/, Dockerfile, pyproject.toml, uv.lock` | What is built |
| `tests/` | App tests and workflow policy tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Dockerfiles, Multi-Stage Builds and Runtime Security"
- The lecture "Design and Deploy Infrastructure for a Production AI API" (the Auto Scaling stack that deploy.sh refreshes)
- A GitHub repository; an AWS IAM role trusted for GitHub OIDC (see the Terraform files of the lecture "A Containerized AI App with a CI/CD Deployment Pipeline")

## Setup
1. Install uv.
2. To run it on GitHub: push to a repository, create the staging and production environments, and set the repository variable AWS_DEPLOY_ROLE_ARN to a role that trusts GitHub OIDC.

## Steps (same order as the video)
1. Read the workflow job by job.
2. Run the test and scan commands locally.
3. Create the environments on GitHub.
4. Open a pull request, then merge.
5. Approve the production deployment.
6. Compare with the Jenkinsfile and azure-pipelines.yml.
7. Run the policy tests.

## Expected output
```
$ uv run ruff check .
All checks passed!
$ uv run pytest -q --junitxml=junit.xml
........                                                                 [100%]
8 passed
$ uvx pip-audit -r requirements.lock.txt --strict
No known vulnerabilities found
GitHub (on main): test -> scan -> build -> deploy-staging -> deploy-production (waits for review)
```

## Troubleshooting
- Error: Could not assume role with OIDC: Not authorized to perform sts:AssumeRoleWithWebIdentity -> The role's trust policy must allow token.actions.githubusercontent.com for your repo and branch (sub claim repo:<owner>/<repo>:ref:refs/heads/main or environment:production)
- Unable to resolve action ... @<sha> -> The SHA must be a commit in that action's repository; copy it from the release tag (git ls-remote)
- pip-audit fails on a new advisory -> Upgrade the package (`uv lock --upgrade-package <name>`), or document an accepted risk with --ignore-vuln and an expiry date
- deploy-production never starts -> It waits for a required reviewer on the production environment: Review deployments in the run

## Try it yourself
- Add Dependabot for github-actions so the pinned SHAs stay current.
- Add CodeQL code scanning for Python.
- Make the smoke test call the LLM path with a canned prompt and check latency.

## What this lab covers
Ship every change through the same safe path: tested, scanned, built once, deployed to staging, checked, approved, then production.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. What the test job runs
2. What the scan job runs
3. Lint the workflow file (actionlint, pinned by digest)
4. Push to GitHub
5. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Needs an AWS OIDC role, ECR, Auto Scaling groups, a domain and a second reviewer

See `CHANGES.md` for what was corrected compared with the first version of these files.
