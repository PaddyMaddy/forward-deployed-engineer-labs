# CSV, JSON, Parquet and Incremental Loads with CDC: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python, pandas/Polars, Parquet, Kafka (Docker), S3/Blob as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Store and move data in the right format and keep copies current without full reloads.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | pytest settings |
| `data/` | 200 sample tickets (CSV) |
| `formats.py` | CSV -> partitioned Parquet with Polars, lazy reads |
| `pandas_version.py` | The same with pandas + pyarrow |
| `object_store.py` | Land Parquet in S3 (moto without an account) |
| `incremental.py` | Watermark load and CDC apply |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Classes, Dataclasses, Pydantic, Generators and Context Managers" (files, JSON)
- The lecture "Joins, Aggregations, CTEs and Window Functions in PostgreSQL" (SQL thinking helps)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run formats.py and compare the file sizes and the query plan.
2. Run pandas_version.py (optional).
3. Land the files in S3 with object_store.py (moto, or your account).
4. Run incremental.py and read how each method treats deletes and duplicates.
5. Run the tests.

## Expected output
```
CSV 18,415 bytes | JSON lines 47,337 bytes | Parquet (zstd, 28 files) 109,382 bytes
      Parquet SCAN [.../lake/tickets/opened_date=2026-11-15/00000000.parquet, ... 2 other sources]
      PROJECT 2/9 COLUMNS
      SELECTION: col("opened_date").is_between([2026-11-15.alias("date"), 2026-11-17.alias("date")])
priority  tickets:  P1 8 | P2 7 | P3 7
(no AWS credentials: using moto's in-memory S3)
uploaded 28 objects, first: s3://paddymaddy-lake/raw/tickets/opened_date=2026-11-01/part-0.parquet
objects for 2026-11-10..19: 10
read back 7 rows; encryption=AES256
watermark load #1: 200 rows, watermark now 2026-11-28T21:30:00Z
watermark load #2 (nothing changed): 0 rows
CDC: {'applied': 4, 'skipped': 1}, applied up to LSN 104, rows now 200
  5003: ('resolved', 2.5)
  5201: ('in_progress', 'P1')
  5010 deleted: True
CDC replay of the same log: {'applied': 0, 'skipped': 5}, unchanged: True
```

## Troubleshooting
- BucketAlreadyOwnedByYou on a real account -> The bucket exists from an earlier run: use it, or choose a new globally unique bucket name
- Timestamps shift by hours -> Parse with an explicit format and time_zone='UTC'; never let the reader guess
- Parquet bigger than CSV -> Expected here: 28 tiny files. Partition only when each file holds tens of MB or more
- Azure upload with `--auth-mode login` is refused -> Your account needs a data role on the storage account, such as Storage Blob Data Contributor; Owner alone is not enough

## Try it yourself
- Partition by month instead of day and compare sizes and the number of files read.
- Add a 'u' event for 5010 after its delete: what should apply_cdc do, and what does it do?

## What this lab covers
Store and move data in the right format and keep copies current without full reloads.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Real S3 (your own account; costs a few cents)
3. Azure Blob variant
4. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- The Azure Blob upload-batch step needs a new storage account (pay-as-you-go resource)

See `CHANGES.md` for what was corrected compared with the first version of these files.
