# Effort and Error Baselines and AS-IS Workflow Mapping: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Baseline

```bash
python tools/baseline.py data/params.json data/time_motion_2026-12-08.csv data/qa_sample_2026-11.csv data/tat_sample_2026-11.csv
```

## 2. AS-IS map

```bash
python tools/make_bpmn.py process/as_is_intake.json process/as_is_intake.bpmn
python tools/check_bpmn.py process/as_is_intake.bpmn
python tools/validate_bpmn_xsd.py process/as_is_intake.bpmn
```

## 3. Tests

```bash
pytest -q
```
