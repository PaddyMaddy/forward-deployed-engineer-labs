# AWS Transform for Mainframe, .NET, VMware and Agentic Factories: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS Transform as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Prepare inputs for AWS Transform, and check its outputs with your own tools before anyone builds on them.

## What's inside
| Folder / file | What it is |
|---|---|
| `prepare_mainframe_input.py` | Packages a mainframe code base with a manifest |
| `verify_extracted_rules.py` | Checks extracted rules against the source |
| `samples/` | Course sample of an extracted-rules file |
| `vmware/` | RVTools sample and wave grouping |
| `notes/` | AWS Transform capabilities, Nov 2026 |
| `archaeology/` | Verification tools |
| `get_carddemo.py` | Downloads AWS CardDemo |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Large-Scale Transformation with AWS Transform" (AWS Transform concepts)
- The lecture "AI Code Archaeology: Call Graphs, Business Rules, Verified Docs" (claim verification)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python get_carddemo.py`.
5. AWS Transform itself needs an AWS account with the service enabled (not needed for the local steps).

## Steps (same order as the video)
1. Package CardDemo.
2. Verify the sample rules file (and later your real AWS Transform export in the same CSV shape).
3. Plan VMware waves from the RVTools sample.
4. Read notes/aws_transform_capabilities.md.
5. Run `pytest -q`.

## Expected output
```
$ python prepare_mainframe_input.py carddemo/app
121 files -> out/carddemo-transform-input.zip (232 KB)
by kind: JCL 38, COBOL program 31, copybook 30, BMS map 17, CICS CSD 2, JCL procedure 2, control cards 1
manifest -> out/carddemo-transform-input.manifest.json

$ python verify_extracted_rules.py samples/transform_rules_sample.csv carddemo/app/cbl
BR-001   VERIFIED     Reject with reason 100 'INVALID CARD NUMBER FOUND' when the card is not in the cross-reference file ...
BR-002   VERIFIED     Reject with reason 101 'ACCOUNT RECORD NOT FOUND' when the account does not exist [CBTRN02C.cbl:395-399]
BR-003   VERIFIED     Reject with reason 102 'OVERLIMIT TRANSACTION' when `ACCT-CREDIT-LIMIT` is below `WS-TEMP-BAL` ...
BR-004   VERIFIED     Reject with reason 103 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION' when the transaction date is after ...
BR-005   VERIFIED     Monthly interest is `TRAN-CAT-BAL` times `DIS-INT-RATE` divided by 1200 [CBACT04C.cbl:462-466]
BR-006   VERIFIED     Fall back to the 'DEFAULT' disclosure group when the account group has no rate [CBACT04C.cbl:436-438]
BR-007   UNSUPPORTED  Charge a late fee of 'LATE FEE' when the payment is overdue [CBACT04C.cbl:518-522]  (not in cited lines: ['LATE FEE'])
6/7 rules verified against the source

$ python vmware/plan_waves.py vmware/rvtools_vinfo_sample.csv
Wave 1: identity (1 VMs, 4 vCPU, 8 GiB, networks ['pg-app']); vendor-master (2 VMs, 12 vCPU, 48 GiB, networks ['pg-db'])
Wave 2: customer-portal (3 VMs, 16 vCPU, 32 GiB, networks ['pg-app', 'pg-dmz-web']); invoice-approval (1 VMs, 4 vCPU, 8 GiB, networks ['pg-app']); ticket-bot (1 VMs, 2 vCPU, 4 GiB, networks ['pg-app'])
Retirement review (powered off): pm-fax-01 (fax-gateway)
```

## Troubleshooting
- A real rule shows UNSUPPORTED -> Check the line numbers (pinned CardDemo commit) and quote identifiers exactly
- RVTools export has other column names -> Map them in plan_waves.py (VM, Powerstate, CPUs, Memory, Network #1, Annotation)

## Try it yourself
- Your task from the video: add an eighth rule to the sample file (reject with reason 103 after the account's expiration date, citing CBTRN02C lines 383 to 387). Predict the verifier's result, run it and explain why.
- Export rules for CBACT04C from your own agent and verify them.
- Add a 'max VMs per wave' limit to plan_waves.py.

## What this lab covers
Prepare inputs for AWS Transform, and check its outputs with your own tools before anyone builds on them.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Mainframe input
2. Check extracted rules
3. VMware waves
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Real S3 upload could not be recorded: the AWS console asked for a sign-in (no credentials typed)
- AWS Transform needs IAM Identity Center (or federation) and a Transform workspace

See `CHANGES.md` for what was corrected compared with the first version of these files.
