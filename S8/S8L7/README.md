# Ingest, Validate and Reconcile a Messy Customer Extract: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Take a real-world messy extract from file to trusted table, with every rule, check and difference explained.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | pytest settings |
| `data/` | Package marker |
| `contracts/` | Data contract |
| `pipeline/` | Package |
| `run.py` | The pipeline |
| `pgtemp.py` | Throwaway PostgreSQL |
| `tests/` | pytest fixture |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "CSV, JSON, Parquet and Incremental Loads with CDC", "Event Streams with Kafka: Ordering and Idempotency", "Data Quality Checks and Reconciliation to a System of Record"
- The lecture "PostgreSQL and MySQL Schemas, Transactions and Indexes" (upserts)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. PostgreSQL: start one with `python pgtemp.py` in a second terminal and set DATABASE_URL to the address it prints, so both runs use the same database. Without DATABASE_URL, each run starts a new, empty one. S3: moto, unless AWS credentials are set.

## Steps (same order as the video)
1. Create the export and open it: list every problem you can see.
2. Compare your list with the rules in transform.py.
3. Run the pipeline and read each section.
4. Decide what to tell the CRM owner about each reconciliation finding.
5. Run it again and confirm nothing changes.
6. Run the tests.

## Expected output
```
read 9 rows (cp1252), 8 after removing duplicates
  FAIL expect_column_values_to_not_be_null (account_id): 1 unexpected, e.g. [None]
  FAIL expect_column_values_to_match_regex (email): 1 unexpected, e.g. ['finance@example']
  FAIL expect_column_values_to_not_be_null (created): 1 unexpected, e.g. [None]
quarantined 3: A-1006 (email), A-1007 (created: 2026-02-30 is not a date), (no id) Prairie Dental Group (sample)
upserted 5 accounts: A-1001 .. A-1005
  A-1001 Acme Retail (sample)       CO 80202  12500.0  active  2026-11-27 20:05:00 UTC   (Colorado -> CO; 14:05 Central)
  A-1004 Kite Logistics (sample)    WA 98101      0.0  closed  2025-01-15 16:00:00 UTC   (the ZZZ habit)
  A-1005 Blue Harbor Bank (sample)  MA 02108  50000.0  active  2026-11-29 14:00:00 UTC   (Mass. -> MA; ZIP 2108 -> 02108)
reconciliation with crm.accounts:
  A-1002: differs: name
  A-1003: differs: credit_limit
  A-1006: missing_in_extract
  A-1008: missing_in_extract
exported: s3://paddymaddy-lake/curated/crm_accounts/run_date=2026-11-30/accounts.parquet
change messages: 5 built, 0 sent (set KAFKA_BOOTSTRAP to send)

(with KAFKA_BOOTSTRAP=localhost:9092) change messages: 5 built, 5 sent
$ kafka-console-consumer.sh ... --formatter-property print.key=true
A-1001	{"account_id": "A-1001", "run_id": "...", "state": "CO", "status": "active"}
...
Processed a total of 5 messages
```

## Troubleshooting
- UnicodeDecodeError -> The file is not UTF-8: extract.read_text() tries UTF-8 and falls back to Windows-1252
- All credit limits are null -> Remove the $ sign and the thousands commas before casting to a number (transform.py)
- Times off by 6 hours -> last_contact is Central time at the Austin office: attach America/Chicago, then convert to UTC

## Try it yourself
- Add a rule for phone numbers (E.164) and a contract check for it.
- Send quarantined rows back to the CRM owner as a CSV with one reason column per check.

## What this lab covers
Take a real-world messy extract from file to trusted table, with every rule, check and difference explained.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. One PostgreSQL for every run (second terminal; keep it running)
2. Run
3. Publish to Kafka (broker from the Kafka demo)
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
