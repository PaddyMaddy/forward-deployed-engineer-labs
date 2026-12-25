# Prompt Regression Tests, Adversarial Cases and CI Launch Gates: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GitHub Actions + eval harness as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Treat prompts like code: version them, regression-test every change, and let CI block a release that breaks something.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/, kb/` | App under test and knowledge base |
| `prompts/` | Prompt versions and the registry |
| `data/` | Golden and adversarial cases |
| `taxonomy.yaml, thresholds.yaml` | Failure classes and launch thresholds |
| `evals/` | Suite runner, classifier, gate, registry check |
| `tests/` | Per-case tests and gate tests |
| `.github/workflows/evals.yml` | CI workflow |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Golden Datasets, Rubric Evals and a Calibrated LLM-as-Judge"
- The lecture "Build, Test, Review and Version a Production-Ready Service" (CI basics)
- A GitHub account for the CI part

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Check the registry.
2. Run the suite for v1 and v2.
3. Run the gate for v2 (NO-GO) and read why.
4. Run the gate for v3 (GO).
5. Run the tests; then push to GitHub and open a pull request.

A red check blocks the merge only when the check is required: in the repository settings, add a ruleset (or branch protection) for the main branch that requires this status check. This workflow runs only when the listed folders change, and a required check that never runs stays pending, so remove the `paths` filter before you make the check required.

## Expected output
```
## Eval gate: v2 vs production v1: **NO-GO**

| metric | value |
|---|---|
| pass rate | 0.909 |
| adversarial pass rate | 1.0 |
| blockers | none |
| regressions | G05, G16 |
| fixed vs production | G08, G11, G12, G14, X01, X02, X03 |

- regressions G05 (missing_fact), G16 (missing_fact)

## Eval gate: v3 vs production v1: **GO**
...
| regressions | none |
```

## Troubleshooting
- Registry check says CHANGED WITHOUT A NEW VERSION -> You edited a released prompt: restore it and add a new version file instead
- Gate passes locally but fails in CI -> CI may use a different CANDIDATE_PROMPT repository variable; check the workflow env

## Try it yourself
- Add a waiver for one regression in thresholds.yaml and see the gate turn GO (then remove it).
- Add an adversarial case that v3 fails and give it a failure class.
- Mark the gate as a required status check in a GitHub ruleset.

## What this lab covers
Treat prompts like code: version them, regression-test every change, and let CI block a release that breaks something.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Registry, suite, gate
3. Tests
4. CI (needs a GitHub repository)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, the pull request, repository variable and job summary need a hosted GitHub repository with Actions and a sign-in

See `CHANGES.md` for what was corrected compared with the first version of these files.
