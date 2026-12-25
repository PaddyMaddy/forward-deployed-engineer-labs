# VSAM-Style Data to PostgreSQL, Strangler Routing and Parallel Run: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GnuCOBOL, Python/Java, PostgreSQL as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Migrate mainframe-style data safely and switch traffic gradually: copybook-driven conversion, reconciliation, a strangler router and a parallel run.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Characterization Tests and Rebuilding One Capability as a Service"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install GnuCOBOL 3.x: macOS `brew install gnucobol`; Debian/Ubuntu `sudo apt install gnucobol`; Windows: a GnuCOBOL 3.2 build for Windows or WSL (Ubuntu). Check with `cobc --version`.
5. No GnuCOBOL? Everything except the COBOL run still works: the tests compare against the recorded legacy output in tests/golden/.

## Steps (same order as the video)
1. Read a copybook with migration/copybook.py.
2. Load the files into SQL and reconcile.
3. Tamper with the database and reconcile again.
4. Start the router; try legacy, shadow, canary and new modes.
5. Run the parallel run.
6. Run `pytest -q`.

## Expected output
```
table               rows src/tgt         control total src/tgt  hashes
account                      8/8           22676.11 / 22676.11  all match
category_balance           12/12           22726.12 / 22726.12  all match
disclosure_group           11/11               217.40 / 217.40  all match
RECONCILED

1. data migrated and reconciled: yes
2. legacy side: GnuCOBOL INTCALC run
3. new side: 10 transactions, total interest 281.58, 7 accounts updated
4. comparison: IDENTICAL (timestamps masked)
```

## Troubleshooting
- legacy side says 'recorded legacy output' -> GnuCOBOL is not installed; the recorded golden output is used instead
- REDEFINES/OCCURS need a manual mapping -> copybook.py stops on purpose: map those fields by hand with the batch team

## Try it yourself
- Point CARDOPS_DB at a PostgreSQL database and run the same reconcile queries there.
- Add an 'explain every diff' column to shadow-diffs.jsonl.

## What this lab covers
Migrate mainframe-style data safely and switch traffic gradually: copybook-driven conversion, reconciliation, a strangler router and a parallel run.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (once)
2. Migrate and reconcile
3. Test the checks on a changed copy
4. PostgreSQL (optional)
5. Router (two terminals)
6. Parallel run and tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- A role-played review with the sample client's batch lead: fictional people, nothing to record

See `CHANGES.md` for what was corrected compared with the first version of these files.
