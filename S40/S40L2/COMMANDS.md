# Writing UAT Scenarios and Triaging Defects: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Workbook

```bash
python tools/uat_workbook.py uat out/uat_workbook.xlsx
```

## 2. UAT reports

```bash
python tools/uat_report.py uat 1 2027-03-05
python tools/uat_report.py uat 2 2027-03-12
```

## 3. Tests

```bash
pytest -q
```
