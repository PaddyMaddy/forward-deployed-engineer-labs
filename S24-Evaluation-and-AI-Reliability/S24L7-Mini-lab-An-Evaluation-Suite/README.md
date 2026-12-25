# An Evaluation Suite with Launch Thresholds Wired into CI: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GitHub Actions + eval harness, LangSmith/Langfuse evals, Python eval harness, RAGAS, promptfoo-style tests as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Assemble a complete evaluation suite with launch thresholds, run it in CI on every change, and keep it current with real user feedback.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/, kb/, prompts/` | App, knowledge base, prompt versions |
| `data/` | All eval data and production feedback |
| `evals/` | Every eval, the suite runner and the harvest script |
| `rubric.yaml, taxonomy.yaml, thresholds.yaml` | Rubric, failure classes, launch thresholds |
| `tests/` | Tests |
| `.github/workflows/eval-suite.yml` | CI |
| `requirements.txt, .env.example` | Packages and settings |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Golden Datasets, Rubric Evals and a Calibrated LLM-as-Judge", "RAGAS Metrics and Agent Task-Success and Tool-Choice Evals", "Prompt Regression Tests, Adversarial Cases and CI Launch Gates"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run the whole suite and read why it is NO-GO.
2. Re-run with the fixed agent runs.
3. Calibrate the judge.
4. Harvest feedback into draft cases and finish one by hand.
5. Push to GitHub and watch the PR and nightly runs.

## Expected output
```
## Eval suite: v3 vs production v1: **NO-GO**

| suite | metric | value |
|---|---|---|
| golden | pass_rate | 1.0 |
| golden | regressions | [] |
| adversarial | pass_rate | 1.0 |
| judge | mean_score | 2.0 |
| judge | judge | heuristic-v1 |
| retrieval | recall_at_3 | 1.0 |
| retrieval | mrr | 1.0 |
| generation | rougeL | 0.495 |
| agent | task_success | 0.8 |
| agent | policy_order_violations | ['A04'] |

- FAIL agent policy-order violations ['A04']

(with --agent-runs data/agent_runs_fixed.jsonl the title says GO)

NEW01  reported 2x  How do I share a OneDrive folder with Maddy?  comments: ['bot said it had no article', 'same again']
NEW02  reported 1x  Teams shows me as Busy all afternoon even when I am free  comments: ['did not mention the calendar rule']
2 draft cases -> data/golden_candidates.jsonl (review them before adding to golden.jsonl)
```

## Troubleshooting
- The nightly job fails on the judge step -> Add OPENAI_API_KEY as a repository secret and JUDGE_MODEL as a repository variable
- Draft cases keep coming back -> Finish them (expected facts) and add them to golden.jsonl, or write the missing KB article

## Try it yourself
- Finish NEW01: write KB-011 for OneDrive sharing and add the case.
- Lower min_rougeL to 0.3 and explain in the PR why.
- Send the nightly results to Langfuse or LangSmith (scripts of the lecture "RAGAS Metrics and Agent Task-Success and Tool-Choice Evals").

## What this lab covers
Assemble a complete evaluation suite with launch thresholds, run it in CI on every change, and keep it current with real user feedback.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run the suite
3. Nightly run with the LLM judge (needs keys)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, the pull request and job summary need a hosted GitHub repository and sign-in
- SIM, the nightly run needs a hosted repository and a paid OpenAI key

See `CHANGES.md` for what was corrected compared with the first version of these files.
