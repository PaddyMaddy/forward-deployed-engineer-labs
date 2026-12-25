# Mini-lab brief: take PriorAuth on ClaimPilot live (UAT, defect log, go-live plan, hypercare report)

Use the material in `uat/`, `golive/` and `hypercare/` (all sample data) and the tools.
1. UAT: run `python tools/uat_report.py uat 1 2027-06-09` and then cycle 2 (`2 2027-06-18`). Triage the defects: which block exit and why?
2. Go-live: run `python tools/readiness.py golive/go_live_checklist.csv 2027-06-19`; write your go-live plan (cutover, rollback triggers, hypercare).
3. Hypercare: run `python tools/hypercare_report.py hypercare/incidents.csv hypercare/daily_kpi.csv 0.80 2027-07-04 my_hypercare_report.md`.
   Would you exit hypercare on 4 July? What if you had to decide on 28 June?
4. Write a five-line exit note. Compare with `final/`.
