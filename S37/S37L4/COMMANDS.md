# Writing the TDD from the BRD: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Rules

```bash
pytest -q test_rules.py
```

## 2. Traceability

```bash
python tools/trace_check.py input/BRD_ClaimPilot_v1.0.md final/TDD_ClaimPilot_v1.0.md final/trace_matrix.csv final/rules/rule_cases.json
```

## 3. All tests

```bash
pytest -q
```
