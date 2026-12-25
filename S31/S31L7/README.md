# Schema Conversion, CDC with Debezium, Validation and Cutover: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Move data from a legacy table into a new model while both keep running, and prove the copy is right before cutting over.

## What's inside
| Folder / file | What it is |
|---|---|
| `docker-compose.yml` | PostgreSQL x2, Kafka (KRaft), Debezium Connect |
| `sql/` | Legacy and new schemas |
| `connector/` | Debezium connector config |
| `cdc/` | Schema conversion and the consumer |
| `validate/` | Reconciliation |
| `runbook/` | Cutover and rollback runbook |
| `samples/` | Captured change events |
| `tests/` | Tests |
| `run_lab.sh` | The whole lab in order |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Data Migration: Mapping, CDC, Dual Writes, Cutover and Rollback" (CDC, dual writes, cutover)
- Docker with about 4 GB free memory

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Docker Desktop (Windows/macOS) or Docker Engine (Linux).
5. Free ports 5433, 5434, 8083 and 9092.

## Steps (same order as the video)
1. Start the containers and register the connector.
2. Run the consumer for the snapshot.
3. Change legacy rows and run the consumer again.
4. Reconcile; corrupt one value and reconcile again.
5. Read the runbook.
6. Run `pytest -q`.

## Expected output
```
{"name":"legacy-custmast","connector":{"state":"RUNNING",...,"version":"3.7.1.Final"},"tasks":[{"id":0,"state":"RUNNING",...}],"type":"source"}
r -> upsert 1000100
r -> upsert 1000101
r -> upsert 1000102
r -> upsert 1000103
applied 4 change events
u -> upsert 1000101
c -> upsert 1000104
d -> delete 1000103
applied 3 change events
source 4 rows, target 4 rows, missing [], extra [], field diffs 0
RECONCILED: ready for cutover
(after corrupting one value)
  diff: (1000101, 'credit_limit', Decimal('45000.00'), Decimal('4500.00'))
NOT RECONCILED: do not cut over
```

## Troubleshooting
- Connector FAILED: logical decoding requires wal_level >= logical -> Use the debezium/postgres image or set wal_level=logical on your server
- Consumer sees nothing -> Topic name is <topic.prefix>.<schema>.<table>: legacy.legacy.custmast
- Disk on the legacy server keeps growing -> An unused replication slot keeps WAL: drop custmast_slot when the migration is finished

## Try it yourself
- Your task from the video: add an email column to the legacy table and the new schema, with a check that it contains an @ sign. Extend `convert` and the reconcile fields, insert a customer with a bad email, and show the reconcile output that proves what your pipeline does with it.
- Add a second table (invoices) to table.include.list and a converter for it.
- Stop the consumer mid-way, restart it, and show the upsert makes replays harmless.

## What this lab covers
Move data from a legacy table into a new model while both keep running, and prove the copy is right before cutting over.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start
2. Connector
3. Sync and change
4. Validate, then break the target on purpose
5. Unit tests
6. Clean up
7. Everything at once (Git Bash)

See `CHANGES.md` for what was corrected compared with the first version of these files.
