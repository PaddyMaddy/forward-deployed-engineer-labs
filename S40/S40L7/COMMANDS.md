# The Executive Close-Out Demo: Outcome, Evidence, Next Steps: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Evidence pack

```bash
python tools/evidence_pack.py kpi/weekly_kpis.csv kpi/params.json uat closeout/business_case.json closeout/evidence_pack.md
```

## 2. Tests

```bash
pytest -q
```
