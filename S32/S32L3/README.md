# Running CardDemo Batch Programs with GnuCOBOL and Tracing Data: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Compile and run a real CardDemo batch job on your PC and prove what it did to the data.

## What's inside
| Folder / file | What it is |
|---|---|
| `get_carddemo.py` | Downloads AWS CardDemo (Apache-2.0) |
| `install_gnucobol.sh` | Installs GnuCOBOL 3.2 |
| `build.sh` | Compiles everything into bin/ |
| `cobol/` | Our helper programs: loader/unloader, abend stub, PARM driver |
| `config/datasets.json` | z/OS dataset names -> local files |
| `setup_data.py` | Loads the data like the setup jobs |
| `run_jcl.py` | Runs a job from its JCL |
| `trace_data.py / trace_run.py` | Data and paragraph tracing |
| `archaeology/` | Copybook and JCL readers (code archaeology tools) |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "COBOL Program Structure, Copybooks and Batch vs CICS", "AI Code Archaeology: Call Graphs, Business Rules, Verified Docs", "Data Archaeology: Schemas, Copybooks and Batch Jobs"
- Ubuntu 24.04 or WSL 2 with GnuCOBOL 3.2 (install_gnucobol.sh)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Windows: do everything inside WSL 2 Ubuntu 24.04.
5. Run `bash install_gnucobol.sh` and `python get_carddemo.py` once.

## Steps (same order as the video)
1. Build with `bash build.sh`.
2. Prepare data with `python setup_data.py`.
3. Run `python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl`.
4. Run `python trace_data.py` and `python trace_run.py 3`.
5. Run `pytest -q`.

## Expected output
```
$ python setup_data.py
LOADKSDS ACCT: 000050 RECORDS LOADED
LOADKSDS XREF: 000050 RECORDS LOADED
LOADKSDS TCAT: 000050 RECORDS LOADED
LOADKSDS DISC: 000051 RECORDS LOADED
LOADKSDS TRAN: EMPTY FILE CREATED
DALYTRAN.ps: 300 fixed-length records of 350 bytes

$ python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl
STEP15   CBTRN02C  RC=0004   DDs: TRANFILE, DALYTRAN, XREFFILE, DALYREJS, ACCTFILE, TCATBALF   SYSOUT -> work/POSTTRAN.sysout.txt
JOB POSTTRAN ENDED, MAXCC=0004
(SYSOUT ends with)  TRANSACTIONS PROCESSED :000000300 / TRANSACTIONS REJECTED  :000000038 / END OF EXECUTION OF PROGRAM CBTRN02C

$ python trace_data.py
== Rejected: 38 transactions
  102 OVERLIMIT TRANSACTION                        x38  e.g. 0000000040455859 card 1142167692878931 amount 715.44
== Accounts: 50 changed; recomputed from the posting rules: 50 expected; mismatches: 0
  account 00000000001: balance +1094.10, cycle credit +1164.87, cycle debit -70.77
  account 00000000002: balance +1576.97, cycle credit +2339.97, cycle debit -763.00
  account 00000000003: balance +1710.65, cycle credit +2590.87, cycle debit -880.22
== Posted amount total 77954.70 = sum of balance changes 77954.70

$ python trace_run.py 3
transaction 1 0000000000683580: 1000-DALYTRAN-GET-NEXT > 1500-VALIDATE-TRAN > 1500-A-LOOKUP-XREF > 1500-B-LOOKUP-ACCT > 2000-POST-TRANSACTION > Z-GET-DB2-FORMAT-TIMESTAMP > 2700-UPDATE-TCATBAL > 2700-B-UPDATE-TCATBAL-REC > 2800-UPDATE-ACCOUNT-REC > 2900-WRITE-TRANSACTION-FILE
transaction 2 0000000001774260: ... > 2700-UPDATE-TCATBAL > 2700-A-CREATE-TCATBAL-REC > 2800-UPDATE-ACCOUNT-REC > 2900-WRITE-TRANSACTION-FILE
transaction 3 0000000006292564: ... > 2700-B-UPDATE-TCATBAL-REC > 2800-UPDATE-ACCOUNT-REC > 2900-WRITE-TRANSACTION-FILE
transaction 4 0000000040455859: 1000-DALYTRAN-GET-NEXT > 1500-VALIDATE-TRAN > 1500-A-LOOKUP-XREF > 1500-B-LOOKUP-ACCT > 2500-WRITE-REJECT-REC
(trace: 48 paragraph entries in work_trace/trace.txt)
```

## Troubleshooting
- libcob: error: ... status 35 -> A DD variable points nowhere: run setup_data.py, check config/datasets.json
- Amounts wrong by a factor or sign -> Compile with -fsign=EBCDIC: CardDemo's ASCII data uses mainframe overpunch signs
- status 39 on OPEN -> The indexed file was created with other key definitions: run setup_data.py again (it recreates them)

## Try it yourself
- Your task from the video: raise the credit limit of the account in the first rejected example, in the account extract, before setup. Predict the rejects and the posted total, then run setup, the job and the trace again.
- Add your own transaction to dailytran.txt that is over the limit and run again.
- Run job TRANREPT (CBTRN03C) the same way: what does its first step (SORT) need?

## What this lab covers
Compile and run a real CardDemo batch job on your PC and prove what it did to the data.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Once
2. Build and prepare
3. Run the job
4. Trace
5. Tests
6. Everything
7. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
