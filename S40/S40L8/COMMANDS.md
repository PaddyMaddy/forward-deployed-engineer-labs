# AI Go-Live: UAT, Defect Log, Go-Live Plan, Hypercare Report: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. UAT

```bash
python tools/uat_report.py uat 1 2027-06-09
python tools/uat_report.py uat 2 2027-06-18
```

## 2. Go-live readiness

```bash
python tools/readiness.py golive/go_live_checklist.csv 2027-06-19
```

## 3. Hypercare

```bash
python tools/hypercare_report.py hypercare/incidents.csv hypercare/daily_kpi.csv 0.80 2027-07-04 my_hypercare_report.md
python tools/hypercare_report.py hypercare/incidents.csv hypercare/daily_kpi.csv 0.80 2027-06-28 my_hypercare_report_early.md
```

## 4. Tests

```bash
pytest -q
```
