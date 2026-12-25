# Evals, LLMOps, Monitoring and Cost Control: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Entra ID, Kubernetes, Terraform, Langfuse, Grafana as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Keep an AI feature trustworthy after launch: evaluation against agreed thresholds, controlled prompt changes, cost control and the right alerts.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "SSO, RBAC, Tenants, and Docker, Kubernetes, CI/CD and Terraform". Work here. |
| `final/evals/` | Golden set and runner |
| `final/llmops/` | Prompt registry and cost control |
| `final/monitoring/alerts.yml` | Alerts |

## Prerequisites
- The lecture "SSO, RBAC, Tenants, and Docker, Kubernetes, CI/CD and Terraform" (starts from its final/)

## Setup
1. Open a terminal in `final/` (or `starter/` to build it yourself).
2. `uv venv`, activate it, then `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Start with the first golden set: copy `evals/golden_claims_first_version.jsonl` over `evals/golden_claims.jsonl`. Run the evals and read the miss (G18).
2. Check whether the miss is the model or the label: the loss date is before the policy started. Correct it to 2026-04-14 and run again.
3. Check the prompt registry.
4. Read the cost and routing rules.
5. Run the tests.

## Expected output
```
LAUNCH THRESHOLDS: PASS
prompts match the reviewed lock
$ pytest -q
27 passed
```

## Troubleshooting
- registry check fails after an edit -> Bump the version in the YAML, get it reviewed, run `python llmops/registry.py lock`

## Try it yourself
- Add five hard cases (blurred photos, mixed Spanish-English) and see which threshold moves.
- Send cost per claim to Langfuse as a score.

## What this lab covers
Keep an AI feature trustworthy after launch: evaluation against agreed thresholds, controlled prompt changes, cost control and the right alerts.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order.

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
