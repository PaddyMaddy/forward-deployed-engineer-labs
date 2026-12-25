# Writing a BRD for an AI Automation: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Lint the template and the BRD

```bash
python tools/brd_lint.py starter/BRD_template.md
python tools/brd_lint.py final/BRD_ClaimPilot_v1.0.md
```

## 2. Export requirements

```bash
python tools/export_requirements.py final/BRD_ClaimPilot_v1.0.md final/requirements.csv
```

## 3. Tests

```bash
pytest -q
```
