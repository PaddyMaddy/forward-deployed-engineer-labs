# SSO, RBAC, Tenants, and Docker, Kubernetes, CI/CD and Terraform: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Entra ID, Kubernetes, Terraform, Langfuse, Grafana as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Secure and ship an AI application the way enterprises require: SSO, role-based access, tenant isolation, PII masking, containers, Kubernetes, CI/CD and infrastructure as code.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "The Full-Stack Claims App and Its SAP, ServiceNow, Legacy Integrations". Work here. |
| `final/claims_api/auth.py` | SSO, RBAC, tenants, PII masking |
| `final/k8s/` | Kubernetes manifests (kustomize) |
| `final/infra/terraform/` | Azure infrastructure |
| `final/.github/workflows/ci-cd.yml` | Pipeline |
| `final/Dockerfile` | Container image |

## Prerequisites
- The lecture "The Full-Stack Claims App and Its SAP, ServiceNow, Legacy Integrations" (starts from its final/)

## Setup
1. Open a terminal in `final/` (or `starter/` to build it yourself).
2. `uv venv`, activate it, then `uv pip install -r requirements.txt`.
3. Optional: Terraform 1.13+, actionlint, kubectl with kustomize, an Azure subscription and an Entra ID tenant.

## Steps (same order as the video)
1. Define the app roles in Entra ID.
2. Build auth.py and add the checks.
3. Run the RBAC tests.
4. Read the container, manifests, pipeline and Terraform; lint them.
5. Run all tests.

## Expected output
```
$ pytest -q
24 passed
```

## Troubleshooting
- 403 'user must belong to exactly one claims business unit' -> Put the user in one of the two business-unit groups in Entra ID
- Pods CrashLoopBackOff with readOnlyRootFilesystem -> Write temporary files only to /tmp (an emptyDir is mounted there)

## Try it yourself
- Add PostgreSQL row-level security on tenant as a second line of defense.
- Add a Kubernetes ValidatingAdmissionPolicy that rejects pods running as root.

## What this lab covers
Secure and ship an AI application the way enterprises require: SSO, role-based access, tenant isolation, PII masking, containers, Kubernetes, CI/CD and infrastructure as code.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up the project (once)
2. Role-based access tests
3. Terraform checks (no Azure sign-in needed)
4. The whole suite
5. The six fixes (corrected files in this folder)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Terraform plan against Azure needs a subscription sign-in and the state storage account rg-tfstate / paddymaddytfstate
- GitHub Actions run with OIDC to Azure, ACR build and an AKS rollout: needs a repository, a federated identity and a paid AKS cluster that does not exist

See `CHANGES.md` for what was corrected compared with the first version of these files.
