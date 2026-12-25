# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## The new question
Add the case to `QA` in `assistant/evals.py` first and run the evals. "Which mugs cost between 5 and 10?" fails: `answer()` knows only "under", so it returns both mugs.
The fix is in `assistant/writer.py`: read the two numbers after "between" and filter on them.

## The new risky word
"dishwasher safe" joins `RISKY`. The white mug's description says it, so its draft stays clean. The navy mug's description doesn't, so the claim is caught.

```bash
python -m assistant.evals
pytest -q
```

The evals end with `17/17 passed`.
