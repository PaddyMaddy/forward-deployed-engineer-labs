# HLD, LLD, API Flows and ADRs for an Enterprise AI Solution: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Design an enterprise AI feature on your own: HLD, LLD, API contract, sequence flow and decisions, checked for completeness.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client and project |
| `brief/` | The task and a sample plan documents |
| `starter/pack/` | Templates to fill in |
| `final/pack/` | A reference answer |
| `tools/` | check_pack.py and the checks it uses |
| `test_pack.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "An HLD with NFRs, AI, Data, Security and Observability Layers", "API Contracts, Sequence Flows and Agent Boundaries", "Writing ADRs and Running a GenAI Architecture Review"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the brief.
2. Run the checker on the starter.
3. Copy the starter to my-pack and write the HLD, contract, sequence, LLD and ADRs.
4. Run the checker until PACK OK.
5. Compare with final/pack.

## Expected output
```
$ python tools/check_pack.py starter/pack
11 gap(s):
  - HLD: NFR-01: target has no number ('empty')
  - HLD: NFR-01: no verification method
  - HLD: NFR-02: target has no number ('empty')
  - HLD: NFR-02: no verification method
  - HLD: NFR-01: not traced to a component
  - HLD: NFR-02: not traced to a component
  - HLD: only 2 NFRs (need at least 6)
  - LLD: 0 failure rows (need at least 5)
  - OpenAPI: only 0 operations (need ask, clause, feedback, re-index)
  - ADR: adr-template.md: file name must be NNNN-lowercase-words.md
  - ADR: 1 decision record(s) (need at least 2)
$ python tools/check_pack.py final/pack
PACK OK
$ pytest -q
3 passed
```

## Troubleshooting
- OpenAPI: ... is not valid under any of the given schemas -> Every response needs a description; every path parameter needs required: true

## Try it yourself
- Add an NFR for answer language (English and Spanish questions) and a failure row for a question in a language the index does not cover.

## What this lab covers
Design an enterprise AI feature on your own: HLD, LLD, API contract, sequence flow and decisions, checked for completeness.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. See the gaps in the starter
2. Work in your own copy
3. Compare with the reference and run the tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
