# Mini-lab: a containerized AI app with a CI/CD deployment pipeline

Goal: every commit to main is tested, scanned, built ONCE into an image, pushed to GHCR (and a copy to Amazon ECR),
deployed to staging, smoke-tested, and promoted to production after a human approval. Nothing secret lives in the repo.

```
git push -> test -> scan -> build (image sha-<commit>) -> GHCR + ECR -> staging (Render) -> smoke -> [approval] -> production (Render) -> smoke
                                         ^ infra/terraform: ECR repo + GitHub OIDC role
```

## Acceptance criteria
1. `docker compose up --build` runs the hardened image locally and /health is healthy.
2. Tests, lint and the dependency audit pass locally with the same commands as CI.
3. Policy tests pass: Dockerfile (non-root, multi-stage, health check), workflow (SHA-pinned actions, least privilege,
   production gated by staging and an environment), Terraform (pinned, locked remote state, OIDC trust limited to main).
4. The same image digest runs in staging and production (build once, promote).
5. Rolling back = redeploying the previous sha-<commit> tag through the same deploy hook.

## Secrets and settings to create (never in the repo)
- Repository variable AWS_ECR_PUSH_ROLE_ARN (Terraform output role_arn)
- Environment secrets RENDER_DEPLOY_HOOK_STAGING / RENDER_DEPLOY_HOOK_PRODUCTION
- Environment "production" with required reviewers
