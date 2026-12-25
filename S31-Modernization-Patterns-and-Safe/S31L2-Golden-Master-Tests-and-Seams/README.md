# Golden-Master Tests and Seams on Legacy Code: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Change legacy code safely: record what it does, add the smallest seams, refactor, and prove that the behavior did not move.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The legacy code as found |
| `final/` | Seams, golden master, refactored code and tests |
| `java/` | The same idea with JUnit 6 approval testing |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Lock Behavior First: Characterization Tests and Seams" (characterization tests, seams)
- The lecture "pytest Fixtures, Mocking and API Regression Tests" (pytest)
- For the Java part: a JDK 21+ and Maven

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the Java part: install a JDK 21+ (e.g. Eclipse Temurin) and Maven 3.9+.

## Steps (same order as the video)
1. Record the golden master from the legacy code.
2. Check the seamed and the refactored versions.
3. Break a rule on purpose and read the differences.
4. Run `pytest -q`.
5. Run the Java test, approve the received file, run again, then change a rule.

## Expected output
```
recorded 576 cases from the legacy code -> golden/statement_master.json
billing: 576 cases, 0 differences
billing_v2: 576 cases, 0 differences
(after the 'harmless' change)
billing_oops: 576 cases, 48 differences
  {"acct_type": "XYZ", "balance": 5000, "due_day": 10, "paid_day": 10, "payments": 0, "promo": false, "today": "2026-11-30"}
    expected {'fee': 0, 'interest': 99.5, 'total': 5099.5}
    actual   {'interest': 0, 'fee': 0, 'total': 5000}
pytest: 6 passed

java (first run): No approved file yet. Review target/statement.received.txt and copy it to src/test/resources/golden/statement.approved.txt
java (after approval): Tests run: 1, Failures: 0, Errors: 0, Skipped: 0
java (late fee changed to 30): Line 23 differs
 expected: 2026-11-30 STD 20.00 0.00 10/25 false -> 0.00 25.00 45.00
 actual:   2026-11-30 STD 20.00 0.00 10/25 false -> 0.00 30.00 50.00
```

## Troubleshooting
- Golden master differs on every run -> Something non-deterministic is inside (clock, random, dict order): put a seam around it before recording
- Floats differ in the last digit -> Compare with the same rounding the legacy code uses; do not 'improve' rounding during the refactor

## Try it yourself
- Your task from the video: add a new input to the cases function (a balance of 0.75 with no payment), record the master again from the starter file and run the check for billing v2. Then let `interest_on` keep interest under fifty cents and count the cases the master flags.
- Add a case generator for negative balances and record again.
- Use approvaltests or pytest-regressions instead of the hand-made recorder.

## What this lab covers
Change legacy code safely: record what it does, add the smallest seams, refactor, and prove that the behavior did not move.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Python
2. Java

See `CHANGES.md` for what was corrected compared with the first version of these files.
