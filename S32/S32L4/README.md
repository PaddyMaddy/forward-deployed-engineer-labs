# Run and Document One CardDemo Batch Program End to End: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Take one legacy batch program from 'nobody knows' to 'run, verified and documented'.

## What's inside
| Folder / file | What it is |
|---|---|
| `lab.sh` | The whole mini-lab in order |
| `verify_interest.py` | Recomputes every interest amount |
| `document_run.py` | Writes the run documentation |
| `cobol/` | Our helper programs |
| `run_jcl.py, setup_data.py, build.sh` | Runner and setup (from the lecture "Running CardDemo Batch Programs with GnuCOBOL and Tracing Data") |
| `archaeology/` | Copybook and JCL readers |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Running CardDemo Batch Programs with GnuCOBOL and Tracing Data"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Windows: inside WSL 2 Ubuntu 24.04.
5. Run `bash install_gnucobol.sh` and `python get_carddemo.py` once.

## Steps (same order as the video)
1. Run `bash lab.sh` (or the steps in COMMANDS.md one by one).
2. Read the verification output.
3. Open `out/CBACT04C_run_documentation.md`.
4. Answer the open questions with your team.

## Expected output
```
$ bash lab.sh
...
STEP15   CBTRN02C  RC=0004   DDs: TRANFILE, DALYTRAN, XREFFILE, DALYREJS, ACCTFILE, TCATBALF   SYSOUT -> work/POSTTRAN.sysout.txt
JOB POSTTRAN ENDED, MAXCC=0004
== snapshot before INTCALC
STEP15   CBACT04C  RC=0000   DDs: TCATBALF, XREFFILE, XREFFIL1, ACCTFILE, DISCGRP, TRANSACT   SYSOUT -> work/INTCALC.sysout.txt
JOB INTCALC ENDED, MAXCC=0000
interest transactions written by CBACT04C: 50
accounts with interest: expected 50, written 50, differences 0
total interest: expected 1279.16, written 1279.16
category balances that fell back to the DEFAULT disclosure group: 100
account records updated as the rules say (balance + interest, cycle totals reset): 49/50  NOT updated: [50]
written out/CBACT04C_run_documentation.md

out/CBACT04C_run_documentation.md, Findings:
- BUG: account(s) [50] got interest transactions but their balance and cycle totals were NOT updated. The last account's PERFORM 1050-UPDATE-ACCOUNT (line 220) sits in the ELSE of IF END-OF-FILE = 'N' inside PERFORM UNTIL END-OF-FILE = 'Y', so the loop ends before it runs. ...
- Every account in the sample data falls back to DEFAULT rates: ACCT-GROUP-ID is blank ...
- 1400-COMPUTE-FEES is called but empty: fees are not implemented in this sample.
- TRAN-DESC of the generated transactions is filled after the text with LOW-VALUES (X'00'), not spaces: 50 records.
```

## Troubleshooting
- INTCALC writes nothing -> TCATBAL must hold balances: run POSTTRAN first
- RUNPARM: module not found -> build.sh compiles CBACT04C as a module (bin/CBACT04C.so); COB_LIBRARY_PATH must include bin

## Try it yourself
- Your task from the video: complete the documentation by hand, with the XREFFIL1 direction and one more open question. Write a characterization test for account 50 (balance not updated, a known defect) and list five things a team needs before migrating this program.
- Give account 1 a real group id and see the rate change.
- Write the same documentation for CBTRN02C from the lecture "Running CardDemo Batch Programs with GnuCOBOL and Tracing Data".

## What this lab covers
Take one legacy batch program from 'nobody knows' to 'run, verified and documented'.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Once
2. Everything in order
3. Step by step
4. Tests
5. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
