# Data Quality Checks and Reconciliation to a System of Record: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python run_pipeline.py
pytest -q
```

## 2. Look at the results

```bash
cat out/quarantine.csv
ls out/lineage
```
