# AI Code Archaeology: Call Graphs, Business Rules, Verified Docs: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match a coding agent (GitHub Copilot agent mode or similar) as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Do code archaeology the trustworthy way: let tools and AI propose, and accept only what the source proves.

## What's inside
| Folder / file | What it is |
|---|---|
| `get_carddemo.py` | Downloads AWS CardDemo (Apache-2.0) at a pinned commit |
| `archaeology/` | Scanner, rule finder, claim verifier |
| `docs/` | The coding agent's draft to verify |
| `prompts/` | The prompt for the coding agent |
| `tests/` | Tests with our own small sample program |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures on legacy systems and portfolio assessment
- Read the lecture "The Mainframe World in Plain Terms: z/OS, CICS, JCL, VSAM and DB2" for COBOL basics if new to it

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python get_carddemo.py` (needs internet access to github.com).

## Steps (same order as the video)
1. Download CardDemo.
2. Run the scanner and open the call graph.
3. Find rule candidates in CBTRN02C.
4. Ask your coding agent with the prompt, or use the included draft.
5. Verify the draft and fix what is unsupported.
6. Run `pytest -q`.

## Expected output
```
$ python -m archaeology.cobol_scan carddemo/app --out out
programs: 44 (19 batch, 25 CICS), lines: 30088
most shared copybooks: CSSETATY(40), COCOM01Y(21), COTTL01Y(21), CSDAT01Y(21), CSMSG01Y(21)
call edges: 161  (literal 63, MOVE/VALUE 39, heuristic 59)
COSGN00C: cics, 6 paragraphs, calls -> ['COADM01C', 'COMEN01C'], files ['WS-USRSEC-FILE']
COMEN01C: cics, 7 paragraphs, calls -> ['COACTUPC', 'COACTVWC', 'COBIL00C', 'COCRDLIC', 'COCRDSLC', 'COCRDUPC', 'COPAUS0C', 'CORPT00C', 'COSGN00C', 'COTRN00C', 'COTRN01C', 'COTRN02C'], files []
CBTRN02C: batch, 26 paragraphs, calls -> ['CEE3ABD'], files ['ACCTFILE', 'DALYREJS', 'DALYTRAN', 'TCATBALF', 'TRANFILE', 'XREFFILE']

$ python -m archaeology.rules carddemo/app/cbl/CBTRN02C.cbl
CBTRN02C.cbl:229-236   IF WS-REJECT-COUNT > 0                         -> END OF EXECUTION OF PROGRAM CBTRN02C
CBTRN02C.cbl:384-391   INVALID KEY                                    -> INVALID CARD NUMBER FOUND
CBTRN02C.cbl:396-404   INVALID KEY                                    -> ACCOUNT RECORD NOT FOUND
CBTRN02C.cbl:407-413   IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL            -> OVERLIMIT TRANSACTION
CBTRN02C.cbl:414-420   IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1: -> TRANSACTION RECEIVED AFTER ACCT EXPIRATION
CBTRN02C.cbl:475-481   INVALID KEY                                    -> TCATBAL record not found for key :
CBTRN02C.cbl:555-562   INVALID KEY                                    -> ACCOUNT RECORD NOT FOUND
CBTRN02C.cbl:715-721   IF  IO-STATUS NOT NUMERIC                      -> FILE STATUS IS: NNNN

$ python -m archaeology.verify_docs docs/CBTRN02C_ai_draft.md carddemo/app/cbl
VERIFIED      Reads the daily transaction file and counts each record in `WS-TRANSACTION-COUNT` [CBTRN02C.cbl:202-206]
... (7 more VERIFIED)
UNSUPPORTED   Rejects with reason 104 'DUPLICATE TRANSACTION ID' when the transaction id already exists ... (not in cited lines: ['DUPLICATE TRANSACTION ID', '104'])

9/10 claims verified
```

## Troubleshooting
- Download blocked -> Clone instead: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo carddemo` then `git checkout 59cc6c2`
- Line numbers in the verifier do not match -> You have a different CardDemo commit: use the pinned one
- Verifier says UNSUPPORTED for a true claim -> Cite the exact lines and quote identifiers exactly as in the source

## Try it yourself
- Ask your agent to explain CBACT04C (interest calculation) and verify its claims.
- Add EVALUATE/WHEN support for 88-level names to the rule finder.

## What this lab covers
Do code archaeology the trustworthy way: let tools and AI propose, and accept only what the source proves.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Get the source
2. Analyze
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
