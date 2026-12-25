# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## What changes
- `agent/approve_cli.py`: `--comment`. A rejection without one is refused (or asked for at the prompt), and the comment goes into the decision entry.
- `agent/audit.py`: `anchor` saves the latest entry number and hash to a second file, and `verify` compares the log with it.
- `tests/test_approval_audit.py`: the cut is found, entries after the anchor are fine, and the comment is kept.

```bash
python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --no --comment "Customer already called"
python -m agent.audit anchor
python -m agent.audit verify
pytest -q
```

Now delete the last line of `out/audit.jsonl` and verify again: it reports the cut. An attacker who can change both files can still hide it, so keep the anchor somewhere else.
