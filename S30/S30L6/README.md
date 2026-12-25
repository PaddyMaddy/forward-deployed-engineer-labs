# Data Archaeology: Schemas, Copybooks and Batch Jobs: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Read legacy data exactly: layouts from copybooks, signed and packed numbers, EBCDIC, and which job changes which file.

## What's inside
| Folder / file | What it is |
|---|---|
| `get_carddemo.py` | Downloads AWS CardDemo (Apache-2.0) |
| `archaeology/` | Copybook, JCL and COBOL readers |
| `data_archaeology.py` | Walkthrough |
| `tests/` | Tests with our own samples |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "AI Code Archaeology: Call Graphs, Business Rules, Verified Docs" (get_carddemo.py)
- The lecture "The Mainframe World in Plain Terms: z/OS, CICS, JCL, VSAM and DB2" helps for COBOL data types

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python get_carddemo.py`.

## Steps (same order as the video)
1. Run `python data_archaeology.py` and read each part.
2. Decode another copybook (CVTRA05Y, transactions).
3. Trace another job (TRANREPT).
4. Run `pytest -q`.

## Expected output
```
== Layout of ACCOUNT-RECORD (CVACT01Y)
Field                       PIC             Usage     Offset  Len
ACCT-ID                     9(11)           DISPLAY        0   11
ACCT-ACTIVE-STATUS          X(01)           DISPLAY       11    1
ACCT-CURR-BAL               S9(10)V99       DISPLAY       12   12
...
ACCT-GROUP-ID               X(10)           DISPLAY      112   10
FILLER                      X(178)          DISPLAY      122  178
record length                                          300

== First two records of acctdata.txt, decoded
{'ACCT-ID': '1', 'ACCT-ACTIVE-STATUS': 'Y', 'ACCT-CURR-BAL': '194.00', 'ACCT-CREDIT-LIMIT': '2020.00', 'ACCT-CASH-CREDIT-LIMIT': '1020.00', 'ACCT-OPEN-DATE': '2014-11-20', 'ACCT-EXPIRAION-DATE': '2025-05-20', 'ACCT-REISSUE-DATE': '2025-05-20', 'ACCT-CURR-CYC-CREDIT': '0.00', 'ACCT-CURR-CYC-DEBIT': '0.00', 'ACCT-ADDR-ZIP': 'A000000000', 'ACCT-GROUP-ID': ''}
...
== Proposed table
CREATE TABLE card.account (
    acct_id bigint,
    acct_active_status varchar(1),
    acct_curr_bal numeric(12,2),
    ...
    acct_group_id varchar(10)
);

== Lineage of POSTTRAN.jcl
STEP15  CBTRN02C  TRANFILE  writes   AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS
STEP15  CBTRN02C  DALYTRAN  reads    AWS.M2.CARDDEMO.DALYTRAN.PS
STEP15  CBTRN02C  XREFFILE  reads    AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS
STEP15  CBTRN02C  DALYREJS  writes   AWS.M2.CARDDEMO.DALYREJS(+1)
STEP15  CBTRN02C  ACCTFILE  updates  AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS
STEP15  CBTRN02C  TCATBALF  updates  AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS

== Lineage of INTCALC.jcl
STEP15  CBACT04C  TCATBALF  reads    AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS
STEP15  CBACT04C  XREFFILE  reads    AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS
STEP15  CBACT04C  XREFFIL1  ?        AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH
STEP15  CBACT04C  ACCTFILE  updates  AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS
STEP15  CBACT04C  DISCGRP   reads    AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS
STEP15  CBACT04C  TRANSACT  writes   AWS.M2.CARDDEMO.SYSTRAN(+1)
```

## Troubleshooting
- Amounts look 100 times too large -> PIC V99 means two implied decimals: use digits()[1] as the scale
- Garbage text from a mainframe file -> It is EBCDIC: decode with cp037 (or your code page), and never convert packed fields as text
- Record length mismatch -> Count FILLER and OCCURS; REDEFINES does not add length

## Try it yourself
- Your task from the video: run the layout on `CVCUS01Y.cpy`, decode the first two records of `custdata.txt` and check the record length. Propose a table, list one field you would question, and print the lineage of one more job.
- Write a COBOL-to-CSV converter for CVTRA05Y.
- Generate JSON Schema instead of DDL.

## What this lab covers
Read legacy data exactly: layouts from copybooks, signed and packed numbers, EBCDIC, and which job changes which file.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Get the source
2. Run
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
