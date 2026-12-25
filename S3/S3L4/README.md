# Classes, Dataclasses, Pydantic, Generators and Context Managers: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Choose between a plain class, a dataclass and a Pydantic model; stream data with a generator; clean up with a context manager.

## What's inside
| Folder / file | What it is |
|---|---|
| `models.py` | Classes, dataclass, Pydantic, generator, context manager |
| `data/` | Sample tickets (two bad rows) |
| `test_models.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Python Core: Data Structures, Functions, Files, JSON and Errors"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the four ways of modeling a ticket in `models.py`.
2. Run `python models.py`.
3. Try invalid data in the Python REPL.
4. Run `pytest -q`.

## Expected output
```
Ticket('INC0010001', 'Payroll export failed', CRITICAL)
TicketEvent(number='INC0010001', kind='escalated', at=datetime.datetime(2026, 11, 30, 9, 0))
skipped row 'Hi': String should have at least 5 characters
skipped row 'Invoice approval email missing': value is not a valid email address: An email address must have an @-sign.
read tickets: 0.7 ms
3 valid tickets; first: {'title': 'VPN drops every 10 minutes', 'caller_email': 'lead-engineer@example.com', 'priority': <Priority.HIGH: 2>, 'tags': ['network', 'vpn']}
```

## Troubleshooting
- ImportError: email-validator is not installed -> Install with `pip install "pydantic[email]"`

## Try it yourself
- Add a `due` datetime field that must be in the future.
- Make read_tickets() also yield the line number of each row.

## What this lab covers
Choose between a plain class, a dataclass and a Pydantic model; stream data with a generator; clean up with a context manager.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
