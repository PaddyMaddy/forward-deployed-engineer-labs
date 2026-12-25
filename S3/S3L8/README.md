# Build a Python System Utility CLI: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Build a real command line tool that support engineers would use, with config, logging, JSON output and tests.

## The plan
Four subcommands:
- `disk`: disk usage of the drive that holds a path
- `largest`: the largest files under a path
- `dupes`: duplicate files under a path
- `env`: the required environment variables

Two flags, typed before the subcommand:
- `--json`: machine-readable JSON instead of readable text
- `-v`: detailed logging

## What's inside
| Folder / file | What it is |
|---|---|
| `sysutil.py` | The CLI |
| `sysutil.toml` | Config: required variables and skipped folders |
| `test_sysutil.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Classes, Dataclasses, Pydantic, Generators and Context Managers", "A Typed, Packaged Python Project with uv, mypy and Logging"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read `sysutil.py` top to bottom.
2. Run each subcommand.
3. Set `SN_INSTANCE_URL` and `SN_USER` and run `env` again.
4. Run `pytest -q`.

## Expected output
```
$ python sysutil.py --json env
{
  "SN_INSTANCE_URL": "MISSING",
  "SN_USER": "MISSING"
}
$ echo $?
1
```

## Troubleshooting
- PermissionError while walking a folder -> Point it at a folder you own, or add the folder to skip_dirs
- tomllib not found -> Use Python 3.11 or later

## Try it yourself
- Add `ports` that lists listening ports with `psutil`.
- Package it with uv as in the lecture "A Typed, Packaged Python Project with uv, mypy and Logging" so `sysutil` works as a command.

## What this lab covers
Build a real command line tool that support engineers would use, with config, logging, JSON output and tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Print the last exit code
3. Set both variables and run again
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
