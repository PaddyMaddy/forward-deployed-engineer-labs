# Mock Decomposition, Customer, Coding and Behavioral Rounds: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match the simulated mock interviews as they looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Rehearse every FDE interview round with a model answer, a rubric and a measurable practice plan.

## What's inside
| Folder / file | What it is |
|---|---|
| `rounds/` | The four rounds: prompts, strong answers, rubrics, coding solution and tests, scorecards |
| `tools/score_rounds.py` | Scorecard summary |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "FDE Interview Loops: What Each Round Tests" (what each round tests)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Do round 1 with a friend as interviewer; score it.
2. Do round 2 as a role play.
3. Solve round 3 yourself before reading windows.py.
4. Tell your own STAR stories.
5. Score all rounds and practice the weakest criteria.

## Expected output
```
overall        3.54  -> HIRE
practice next: behavioral.impact, behavioral.specificity, coding.communication
```

## Troubleshooting
- yaml.scanner.ScannerError -> Keep the scorecard format exactly as the sample (two spaces, scores as a flow mapping)

## Try it yourself
- Add a fifth round: a take-home review of someone else's RAG code.
- Time-box each round and record yourself.

## What this lab covers
Rehearse every FDE interview round with a model answer, a rubric and a measurable practice plan.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Coding round
2. Scorecards

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Mock interview recording with people on video (round 1, Paddy as candidate)
- Mock interview recording (round 1 whiteboard decomposition)
- Mock customer role play (Maddy as head of operations)
- Mock customer role play (Paddy's answer)
- Mock coding round recording (Paddy talking while writing the code)
- Mock behavioral round

See `CHANGES.md` for what was corrected compared with the first version of these files.
