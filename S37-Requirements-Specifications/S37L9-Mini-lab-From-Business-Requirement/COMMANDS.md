# From Business Requirement to BRD, TDD and AI Specification: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Check the reference answer

```bash
python tools/brd_lint.py final/BRD_PriorAuth_v1.0.md
python tools/trace_check.py final/BRD_PriorAuth_v1.0.md final/TDD_PriorAuth_v1.0.md final/trace_matrix.csv
python tools/ai_spec_check.py final/AI_Spec_PriorAuth_v1.0.md
```

## 2. Check your work

```bash
python tools/brd_lint.py starter/BRD_template.md
python tools/ai_spec_check.py starter/AI_Spec_template.md
```

## 3. Tests

```bash
pytest -q
```
