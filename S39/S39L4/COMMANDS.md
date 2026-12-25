# Mid-Sprint Evals, Telemetry, Feedback and Production-Reality Tests: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Evals: old vs new extractor

```bash
cd claimpilot-slice
python evals/run_slice_evals.py ../starter/claimpilot-slice/app/extract.py
python evals/run_slice_evals.py
```

## 2. Feedback to regression cases

```bash
python evals/add_feedback_cases.py feedback/reviewer_feedback.csv evals/regression_cases.jsonl
```

## 3. Tests

```bash
pytest -q tests
```
