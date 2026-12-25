# Python Core: Data Structures, Functions, Files, JSON and Errors: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Read a JSON export, validate each record, summarize it with dicts, sets and Counters, and write JSON and CSV reports.

## What's inside
| Folder / file | What it is |
|---|---|
| `orders.py` | The script |
| `data/` | Sample orders (one bad row) |
| `test_orders.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Python 3.13 and VS Code from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Open `data/orders.json`.
2. Read `orders.py` function by function.
3. Run `python orders.py`.
4. Open the files in `out/`.
5. Run `pytest -q`.

## Expected output
```
{
  "orders": 3,
  "revenue": 814.86,
  "customers": [
    "Acme Retail (sample)",
    "Maddy",
    "Paddy"
  ],
  "revenue_by_city": {
    "Seattle": 459.9,
    "Denver": 229.99,
    "Austin": 124.97
  },
  "top_sku": "KB-01",
  "rejected": [
    {
      "id": "PM-1005",
      "reason": "PM-1005: quantity 'two' for MS-02 is not a positive whole number"
    }
  ]
}
```

## Troubleshooting
- FileNotFoundError: data/orders.json -> Run the script from the top folder of these files
- UnicodeDecodeError on Windows -> Keep `encoding="utf-8"` on every open()

## Try it yourself
- Add a `--status refunded` option with argparse.
- Reject orders whose price is negative.

## What this lab covers
Read a JSON export, validate each record, summarize it with dicts, sets and Counters, and write JSON and CSV reports.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
