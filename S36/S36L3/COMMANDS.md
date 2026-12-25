# A Scoping Workshop: RAID Log and PoC-to-Production Plan: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. RAID summary

```bash
python tools/raid_report.py raid/raid_log.csv 2026-12-16
python tools/raid_report.py raid/raid_log.csv 2026-12-23 2027-01-11
```

## 2. Tests

```bash
pytest -q
```
