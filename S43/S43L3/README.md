# Characterization Tests and Rebuilding One Capability as a Service: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Pin legacy behavior with characterization tests before rewriting, then rebuild one capability and prove it matches to the cent.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Inventory, Business Rules and the Modernization Strategy"
- GnuCOBOL 3.x (optional; recorded output used without it)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install GnuCOBOL 3.x: macOS `brew install gnucobol`; Debian/Ubuntu `sudo apt install gnucobol`; Windows: a GnuCOBOL 3.2 build for Windows or WSL (Ubuntu). Check with `cobc --version`.
5. No GnuCOBOL? Everything except the COBOL run still works: the tests compare against the recorded legacy output in tests/golden/.

## Steps (same order as the video)
1. Run the legacy batch (or read tests/golden/ if you have no GnuCOBOL).
2. Read the Python rebuild.
3. Run it and compare with the legacy output.
4. Change the rounding on purpose and watch the comparison fail.
5. Start the API and ask for an interest preview.
6. Run `pytest -q`.

## Expected output
```
INTCALC: no account for balance row 00000000199
INTCALC run date      : 2026-11-30
balance rows read     : 0000012
accounts read/updated : 0000008/0000007
interest transactions : 0000010
DEFAULT rate used     : 0000001
orphan balance rows   : 0000001
total interest posted :         281.58

IDENTICAL: TRANOUT.dat, ACCTOUT.dat match field by field (masked: proc_ts)
```

## Troubleshooting
- cobc: command not found -> Install GnuCOBOL, or skip the legacy run: the golden files are the recorded legacy output
- INTCALC: cannot open input, status 35 -> A DD_ variable points to a missing file; run from the project folder with tools/run_legacy.sh
- Signs look strange in the .dat files -> Zoned decimals carry the sign in the last character: { A-I are positive, } J-R negative

## Try it yourself
- Your task from the video: in the sample data script, add account 109 with a current balance of 250 dollars, in the standard rate group (A followed by nine zeros), with one category balance of 100 dollars for type 01 and category 1. Regenerate the data, run the legacy batch, copy the new golden files, then run the service and the comparison. Work out the interest by hand first.
- Add an account with two DEFAULT categories and regenerate the golden files from the legacy run.
- Write BR-6 (fees) as a pending test that documents the stub.

## What this lab covers
Pin legacy behavior with characterization tests before rewriting, then rebuild one capability and prove it matches to the cent.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (once)
2. Legacy run (needs GnuCOBOL)
3. New service
4. API
5. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
