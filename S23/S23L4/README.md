# Building and Cleaning an Instruction-Tuning Dataset: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Turn messy real-world support data into a clean instruction-tuning dataset and a preference dataset that TRL can train on.

## What's inside
| Folder / file | What it is |
|---|---|
| `data/` | Raw sample tickets and reviewer comparisons (the scripts write data/processed/) |
| `pii.py` | Redaction rules |
| `build_sft_dataset.py` | Builds the SFT dataset |
| `build_pref_dataset.py` | Builds the DPO dataset |
| `explore_public.py` | Shows two public dataset formats |
| `test_dataset.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Classes, Dataclasses, Pydantic, Generators and Context Managers" (Python data handling)
- The lecture "Preparing Data for Fine-Tuning: Instructions and Preferences" (instruction and preference data, theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Open `data/raw_tickets.jsonl` and list what is wrong with it.
2. Run `python explore_public.py` to see the Alpaca and preference formats.
3. Read `pii.py` and `build_sft_dataset.py`.
4. Run `python build_sft_dataset.py` and read the report.
5. Run `python build_pref_dataset.py`.
6. Run `pytest -q`.

## Expected output
```
{
 "loaded": 24,
 "after_language_filter": 23,
 "after_quality_filter": 21,
 "pii_redactions": {"EMAIL": 1, "EMPLOYEE_ID": 1, "IP_ADDRESS": 1, "PHONE": 1, "SECRET": 1},
 "after_dedupe": 19,
 "categories": {"access": 2, "email": 4, "hardware": 3, "password": 4, "software": 4, "vpn": 2},
 "train": 15,
 "test": 4
}

{
 "loaded": 14,
 "preferred": {"a": 9, "b": 4, "tie": 1},
 "after_dropping_ties": 13,
 "train": 9,
 "test": 4
}

...   [100%]
3 passed
```

## Troubleshooting
- explore_public.py fails with a connection error -> It needs internet access to huggingface.co; the build scripts work offline
- Counts differ after you edit the raw data -> Expected: the report shows what each filter removed; update the test numbers on purpose

## Try it yourself
- Add a rule that redacts ticket URLs.
- Stratify the split by category (cast the column to ClassLabel first, then `stratify_by_column='category'`).
- Push the dataset to a private Hub repository with `DatasetDict.push_to_hub` (needs a token).

## What this lab covers
Turn messy real-world support data into a clean instruction-tuning dataset and a preference dataset that TRL can train on.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Look at public formats
3. Build the datasets

See `CHANGES.md` for what was corrected compared with the first version of these files.
