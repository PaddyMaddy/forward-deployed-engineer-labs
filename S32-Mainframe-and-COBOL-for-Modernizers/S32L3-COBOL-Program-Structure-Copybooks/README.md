# COBOL Program Structure, Copybooks and Batch vs CICS: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match z/OS, ISPF and CICS (screens) and GnuCOBOL as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Read and run COBOL: program structure, copybooks, files and paragraphs, and the difference between batch and CICS programs.

## What's inside
| Folder / file | What it is |
|---|---|
| `samples/` | Our own batch and CICS sample programs, copybook and data |
| `program_tour.py` | Structure of any COBOL program at a glance |
| `archaeology/` | COBOL reader used by the tour (code archaeology tools) |
| `notes/` | Batch vs CICS |
| `get_carddemo.py` | Downloads AWS CardDemo |
| `install_gnucobol.sh` | Installs GnuCOBOL 3.2 |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "The Mainframe World in Plain Terms: z/OS, CICS, JCL, VSAM and DB2" (z/OS, CICS, JCL, VSAM, DB2 in plain terms)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Windows: install WSL 2 with Ubuntu 24.04 (`wsl --install -d Ubuntu-24.04`) and run the GnuCOBOL steps inside it.
5. Run `bash install_gnucobol.sh` once.

## Steps (same order as the video)
1. Read the sample program and its copybook.
2. Compile and run it.
3. Download CardDemo and tour a batch and a CICS program.
4. Read the CICS sample and the comparison notes.
5. Run `pytest -q`.

## Expected output
```
$ bash samples/run_sample.sh
OVER LIMIT: 000102 Acme Retail (sample)           BALANCE       43,850.00
ACCOUNTS READ   : 00004
TOTAL BALANCE   :       79,225.00
OVER LIMIT      : 00001
RETURN CODE: 4

$ python program_tour.py carddemo/app/cbl/CBACT01C.cbl carddemo/app/cbl/COACTVWC.cbl
== CBACT01C: batch, 379 code lines
divisions : IDENTIFICATION (line 22), ENVIRONMENT (line 26), DATA (line 50), PROCEDURE (line 140)
sections  : INPUT-OUTPUT, FILE, WORKING-STORAGE
copybooks : CVACT01Y, CODATECN
files     : ACCTFILE-FILE -> DD ACCTFILE; OUT-FILE -> DD OUTFILE; ARRY-FILE -> DD ARRYFILE; VBRC-FILE -> DD VBRCFILE
paragraphs: 16 (first: 1000-ACCTFILE-GET-NEXT, 1100-DISPLAY-ACCT-RECORD, 1300-POPUL-ACCT-RECORD, 1350-WRITE-ACCT-RECORD)

== COACTVWC: online (CICS), 811 code lines
divisions : IDENTIFICATION (line 21), ENVIRONMENT (line 29), DATA (line 32), PROCEDURE (line 261)
sections  : INPUT-OUTPUT, WORKING-STORAGE, LINKAGE
copybooks : CVCRD01Y, COCOM01Y, DFHBMSCA, DFHAID, COTTL01Y, COACTVW, CSDAT01Y, CSMSG01Y, CSMSG02Y, CSUSR01Y, CVACT01Y, CVACT02Y, CVACT03Y, CVCUS01Y
files     : (none: online programs use CICS file commands)
paragraphs: 34 (first: 0000-MAIN, COMMON-RETURN, 0000-MAIN-EXIT, 1000-SEND-MAP)
CICS      : READ DATASET x3, SEND x3, HANDLE x2, RETURN x2, XCTL PROGRAM x1, RETURN TRANSID x1, SEND MAP x1, RECEIVE MAP x1, ABEND x1
```

## Troubleshooting
- cobc: command not found -> Run install_gnucobol.sh (or `sudo apt install gnucobol3` for 3.1.2) inside Ubuntu/WSL
- libcob: error: file not found (status 35) -> The DD variable is missing or wrong: DD_ACCTIN must point at the data file
- The CICS sample does not compile -> Expected: EXEC CICS needs the CICS translator on z/OS

## Try it yourself
- Your task from the video: tour `CBTRN02C` and `COSGN00C` and write three lines about each. Then change one balance in `accounts.dat`, run the sample again and explain the return code.
- Add a paragraph that counts accounts per first digit of the id.
- Tour COSGN00C and draw its screen flow.

## What this lab covers
Read and run COBOL: program structure, copybooks, files and paragraphs, and the difference between batch and CICS programs.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. GnuCOBOL (Ubuntu / WSL, once)
2. Sample program
3. CardDemo tour
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Hardware: ISPF, SDSF and a CICS region need a z/OS mainframe system

See `CHANGES.md` for what was corrected compared with the first version of these files.
