# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## What changes
- `shift_traffic.py` reads the comparator's stats and refuses a step up when the candidate's p95 latency is more than 50 percent above the primary's. No figures also means refused, because missing evidence isn't good evidence.
- `tests/test_shift_traffic.py` has the two fake stats documents, `FAST` (passes) and `SLOW` (refused).

The stats cover everything since the comparator started, so restart it for a fresh measurement.

```bash
python -m pytest -q
```

## Two lines for the client's runbook
- Anyone on call may run `python shift_traffic.py rollback`, at any time and without asking first. They tell the service owner afterwards.
- The climb restarts only with new evidence: the cause is known and fixed, then a fresh parallel run with at least 30 identical answers and the latency rule met, then 10, 50 and 100 percent in order.
