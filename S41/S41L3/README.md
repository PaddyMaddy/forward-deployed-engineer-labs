# A Productization Memo from Repeated Workarounds: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Spot what should become product from field work: group repeated workarounds, score them with evidence, and write a decision memo a product lead can act on.

## What's inside
| Folder / file | What it is |
|---|---|
| `find_candidates.py` | Groups workarounds into themes and scores them |
| `memo_template.md` | Productization memo template |
| `productization_memo.md` | Finished memo for the top candidate |
| `pyproject.toml` | pytest settings |
| `requirements.txt` | Packages |
| `data/` | Theme rules and the product idea per theme |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "From One Customer to Many: What to Productize", "Long-Term Governance: Success Metrics and Engagement Growth" (what to productize, success metrics)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the workaround log and the theme rules.
2. Run `find_candidates.py`.
3. Decide PRODUCTIZE / WATCH / DISCARD and check the rule in the code.
4. Write your memo from `memo_template.md`; compare with `productization_memo.md`.
5. Run `pytest -q`.

## Expected output
```
15 workarounds, 3 engagements, 143 hours
 score decision    clients  hours  theme
  15.7 PRODUCTIZE        3     47  Enterprise API pagination and retries (ServiceNow, SAP)  [W01, W05, W06, W10]
  13.5 PRODUCTIZE        3     27  Enterprise SSO for internal assistants  [W02, W09, W15]
   7.2 PRODUCTIZE        3     29  Golden-question evals done by hand  [W03, W07, W12]
   4.4 WATCH             2     11  Cost and latency telemetry per request  [W08, W14]
   2.1 WATCH             2     13  Document cleaning before chunking  [W04, W11]
   2.0 DISCARD           1     16  Unclassified (one-off)  [W13]
```

## Troubleshooting
- A workaround lands in the wrong theme -> Themes match in order: put the more specific theme first in themes.yaml
- Scores look arbitrary -> Write down how effort and confidence were estimated in the memo (section 4)

## Try it yourself
- Add your own workaround log from a project and re-run.
- Change the confidence rule and see whether the decisions change.

## What this lab covers
Spot what should become product from field work: group repeated workarounds, score them with evidence, and write a decision memo a product lead can act on.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
