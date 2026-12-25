# Async I/O Done Right and a Practical Complexity Refresh: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Make I/O-bound code fast and safe with asyncio, and recognize when an algorithm will not scale.

## What's inside
| Folder / file | What it is |
|---|---|
| `async_calls.py` | Concurrent calls with limits and timeouts |
| `complexity.py` | O(n^2) vs O(n) measured |
| `test_async_and_complexity.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Python Core: Data Structures, Functions, Files, JSON and Errors"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read `async_calls.py`.
2. Run `python async_calls.py`.
3. Change `max_in_flight` to 2 and 10 and compare.
4. Run `python complexity.py`.
5. Run `pytest -q`.

## Expected output
```
sequential  10 calls in 5.01 s, ok=10
concurrent  10 calls in 1.00 s, ok=10
partial failure: [(12, True, None), (13, False, 'HTTPStatusError'), (99, False, 'TimeoutError')]
n= 1000: O(n^2)     11.6 ms   O(n)   0.12 ms
n= 2000: O(n^2)     47.1 ms   O(n)   0.28 ms
n= 4000: O(n^2)    185.2 ms   O(n)   0.44 ms
```

## Troubleshooting
- TypeError after you replace `asyncio.sleep` with `time.sleep` -> Remove the `await` in front of it too, and add `import time`: `time.sleep` returns nothing to wait for
- AttributeError: module 'asyncio' has no attribute 'TaskGroup' -> Use Python 3.11 or later
- Times differ from the video -> They depend on your machine; the ratios are what matter

## Try it yourself
- Add a retry with exponential backoff for 503 answers.
- Replace the mock with a real public API and set max_in_flight to respect its rate limit.

## What this lab covers
Make I/O-bound code fast and safe with asyncio, and recognize when an algorithm will not scale.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
