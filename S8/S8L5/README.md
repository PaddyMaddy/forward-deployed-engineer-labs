# Data Quality Checks and Reconciliation to a System of Record: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Trust data you deliver: contract checks, quarantine, reconciliation with the system of record and lineage.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | pytest settings |
| `data/` | Daily extract from the ticket tool (sample) |
| `contracts/` | Data contract |
| `checks.py` | Expectation-style checks |
| `reconcile.py` | Totals, per-day and row-level reconciliation |
| `lineage.py` | OpenLineage run event |
| `run_pipeline.py` | The pipeline |
| `pgtemp.py` | Throwaway PostgreSQL |
| `tests/` | pytest fixture |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "CSV, JSON, Parquet and Incremental Loads with CDC"
- The lecture "Joins, Aggregations, CTEs and Window Functions in PostgreSQL"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. PostgreSQL: DATABASE_URL, or nothing (embedded-postgres in the requirements starts a temporary one).

## Steps (same order as the video)
1. Read the contract and the checks.
2. Run the pipeline and read each section of the output.
3. Open the quarantine file and the lineage event.
4. Run the tests.

## Expected output
```
Data quality (contract time_entries.yaml):
  PASS  expect_table_row_count_to_be_between                  34 rows
  PASS  expect_column_values_to_not_be_null        entry_id   0 unexpected
  FAIL  expect_column_values_to_be_unique          entry_id   1 unexpected, e.g. ['TE-1003']
  FAIL  expect_column_values_to_not_be_null        agent      1 unexpected, e.g. [None]
  FAIL  expect_column_values_to_be_in_set          agent      1 unexpected, e.g. ['Ghost (sample)']
  FAIL  expect_column_values_to_be_between         hours      1 unexpected, e.g. [25.0]
  PASS  expect_column_values_to_match_regex        entry_id   0 unexpected
Quarantined 4 rows -> out/quarantine.csv; staged 30 rows
Reconciliation with billing.time_entries:
  system_of_record   30 rows  52.50 hours
  extract            30 rows  54.50 hours
  day 2026-11-04: system of record 10.50 h, extract 11.50 h
  day 2026-11-06: system of record 10.50 h, extract 11.50 h
  TE-1007: missing_in_extract (system of record 1.00, extract None)
  TE-1012: different (system of record 0.50, extract 2.50)
  TE-1031: not_in_system_of_record (system of record None, extract 1.00)
Lineage event: time_entries_daily COMPLETE inputs sha256 296216b6dc8c
```

## Troubleshooting
- blocking check failed: row_count_between -> The extract is (nearly) empty: stop and ask the source owner; never load it
- Reconciliation shows every row as different -> Compare types: numeric(5,2) vs float, trimmed vs untrimmed text, time zones

## Try it yourself
- Add a freshness check: the newest entry_date must be at most 2 days old.
- Run the same contract in GX Core (expect_column_values_to_be_unique etc.) and compare the results.

## What this lab covers
Trust data you deliver: contract checks, quarantine, reconciliation with the system of record and lineage.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Look at the results

See `CHANGES.md` for what was corrected compared with the first version of these files.
