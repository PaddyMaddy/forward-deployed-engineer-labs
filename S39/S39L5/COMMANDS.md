# A One-Week Deployment Sprint with a Mid-Sprint Change: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Work in the starter

```bash
cd starter/claimpilot-slice
pytest -q tests
```

## 2. Check the reference answer

```bash
cd ../../final/claimpilot-slice
pytest -q tests
python evals/run_slice_evals.py
python scripts/run_slice.py
```
