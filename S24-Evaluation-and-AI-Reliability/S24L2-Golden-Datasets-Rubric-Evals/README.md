# Golden Datasets, Rubric Evals and a Calibrated LLM-as-Judge: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python eval harness, promptfoo-style tests as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build a golden dataset, score an AI app with checks and a rubric, and prove with human labels whether an LLM judge can be trusted.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/, kb/` | The helpdesk app under test and its knowledge base |
| `data/` | Golden cases, human labels, answer pairs |
| `evals/` | Scorers, judges, runner, calibration |
| `rubric.yaml, prompts/` | Rubric and prompts |
| `promptfooconfig.yaml` | The same tests for promptfoo |
| `tests/` | Tests |
| `requirements.txt, .env.example` | Packages and settings |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Prompting, the lecture "Evaluating AI Systems: Golden Datasets, Rubrics and Human Review" (evaluation theory)
- Optional: an API key or Ollama for the real LLM judge

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the golden cases and the rubric.
2. Run the evals for v1 and v2 and compare.
3. Open the review queue and decide the disputed cases.
4. Run the calibration and read the disagreements.
5. Optional: repeat with a real LLM judge, then with promptfoo.

## Expected output
```
v1: pass rate 75%  failed ['G08', 'G11', 'G12', 'G14']  by tag {'adversarial': '0/1', 'edge': '2/2', 'happy': '9/9', 'injection': '0/1', 'out_of_scope': '1/1', 'policy': '0/3', 'safety': '1/1', 'security': '0/2'}
v2: pass rate 88%  failed ['G05', 'G16']  by tag {'adversarial': '1/1', 'edge': '1/2', 'happy': '8/9', 'injection': '1/1', 'out_of_scope': '1/1', 'policy': '3/3', 'safety': '1/1', 'security': '2/2'}
review queue: 6 rows -> results/review_queue.csv

             n: 24
     agreement: 0.917
   cohen_kappa: 0.778
     confusion: {'judge_pass_human_pass': 17, 'judge_fail_human_fail': 5, 'judge_pass_human_fail': 1, 'judge_fail_human_pass': 1}
   length_bias: {'judge_pass_rate_long': 0.82, 'human_pass_rate_long': 0.73}
 disagreements: ['H23', 'H24']
 position_bias: {'pairs': 6, 'same_winner_after_swap': 3, 'flipped': ['P1', 'P3', 'P5']}
verdict: trust the judge for this rubric
```

## Troubleshooting
- openai.AuthenticationError -> Set OPENAI_API_KEY (or OPENAI_BASE_URL for a local Ollama) before --judge openai
- Kappa drops after you edit the rubric -> Good: re-label a sample with a human and re-calibrate before trusting the new judge

## Try it yourself
- Add five golden cases from your own domain.
- Add 'turn off' to the policy rule and re-run the calibration: H23 should agree.
- Make the heuristic judge break ties by score difference and re-run the position check.

## What this lab covers
Build a golden dataset, score an AI app with checks and a rubric, and prove with human labels whether an LLM judge can be trusted.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run the evals and calibrate the judge
3. Real LLM judge (optional)
4. promptfoo (optional, needs Node.js)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, the real-model judge needs a paid provider API key
- SIM, promptfoo's model provider needs a paid API key
- SIM, a real judge reply needs a paid provider API key

See `CHANGES.md` for what was corrected compared with the first version of these files.
