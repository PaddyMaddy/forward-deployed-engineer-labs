# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## What changes
- `fingerprint()` in `tools/db_cutover.py` also counts the catalog items per brand.
- `--break-price` changes one price in the target. The counts still match, but the hash and the price total don't, so the rehearsal rolls back.

```bash
python tools/db_cutover.py --rehearse
python tools/db_cutover.py --rehearse --break-price
pytest -q
```

## Two lines for the cutover runbook
- The client's IT lead decides to roll back, on the advice of the PaddyMaddy engineer who runs the reconciliation. If the lead can't be reached, the engineer rolls back.
- If a mismatch isn't explained within 15 minutes, or the agreed window has less than 30 minutes left, roll back.

The minutes are examples. Set them from your timed rehearsal on a copy of production.
