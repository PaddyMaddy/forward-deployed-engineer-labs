# Capstone Discovery and the Design Pack: BRD, TDD, AI Spec, SOW, ADRs: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Write the documents that turn a discovery into a signed engagement, and keep them honest with an automatic traceability check.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The discovery notes. Work here. |
| `final/docs/` | BRD, TDD, AI spec, SOW, ADRs |
| `final/tools/check_pack.py` | Pack checker |
| `final/tests/` | 2 tests |

## Prerequisites
- Engineering, discovery and design documents

## Setup
1. Open a terminal in `final/` (or `starter/` to build it yourself).
2. `uv venv`, activate it, then `uv pip install pytest`. The checker itself needs only Python.

## Steps (same order as the video)
1. Read the discovery notes.
2. Write the BRD, then the TDD with its trace table.
3. Write the AI spec and the SOW.
4. Record three ADRs.
5. Run the checker and the tests.

## Expected output
```
design pack complete: 4 documents, 3 ADRs, every BR traced
$ pytest -q
2 passed
```

## Troubleshooting
- 'BR-0x is not traced in TDD.md' -> Add a row for it in the traceability table with a component and a tests/ file

## Good to know
`docs/BRD.md` still has the wrong regulatory line in section 6, so you can correct it yourself as in the video. The files of the next lecture have the corrected line.

## Try it yourself
- Add BR-10 (customer notifications) and trace it.
- Write ADR 0004 for the choice of Azure over AWS.

## What this lab covers
Write the documents that turn a discovery into a signed engagement, and keep them honest with an automatic traceability check.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order.

See `CHANGES.md` for what was corrected compared with the first version of these files.
