# Close-out evidence pack (generated)

| Claim on the slide | Value | Source | How |
|---|---|---|---|
| Intake effort per claim | 14.0 -> 4.48 min | kpi/weekly_kpis.csv, last 4 weeks average | workbench timestamps + week-4 time study |
| Critical keying error rate | 6.5% -> 1.28% | kpi/weekly_kpis.csv, CMH QA sample 200 claims a week | QA by CMH, not PaddyMaddy |
| Turnaround p90 | 5.0 -> 0.85 business days | kpi/weekly_kpis.csv | CoreClaims + ClaimPilot timestamps |
| Straight-through rate | 38% (week 1) -> 59% (week 8) | kpi/weekly_kpis.csv | ClaimPilot database |
| Reviewer satisfaction | 4.3 of 5 | Survey week 8 (14 of 16 responded) | M8 |
| UAT | 19 of 20 scenarios passed in cycle 2; open S1/S2: none | uat/results_cycle2.csv, uat/defects.csv | uat_report.py |
| Pilot savings (8 weeks) | $73,965 (82.6% of plan), net of run cost $41,965 | kpi_tracker.py | claims x adoption x (baseline - actual cost per claim) |
| Saving per claim now | $6.50 | last 4 weeks | baseline $9.38 per claim |
| Full-scale benefit per month (projection) | $111,065 vs plan $115,425 (96.2%) | 18,000 claims x 95% x saving per claim now | assumes pilot performance holds at scale (risk: other regions' document mix) |
| Business case (approved Dec 2026) | net $2,167,063 over 36 months, payback month 12, ROI 175.48% | Business case v1.0, out/summary.md | USD cost model |
