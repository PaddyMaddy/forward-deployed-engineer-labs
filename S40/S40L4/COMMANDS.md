# A Go-Live Checklist, Rollback Plan and Incident Drill: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Readiness

```bash
python tools/readiness.py golive/go_live_checklist.csv 2027-03-17
```

## 2. Reconciliation

```bash
python tools/reconcile.py data/claimpilot_registered_2027-03-22.csv data/coreclaims_export_2027-03-22.csv
```

## 3. Tests

```bash
pytest -q
```
