# TO-BE BPMN Swimlanes and a Value-vs-Risk Use-Case Matrix: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. TO-BE map

Once, before the first check: download the official BPMN 2.0 schema files into `xsd\` (the script also validates the file).

```bash
python tools/validate_bpmn_xsd.py process/to_be_intake.bpmn
```

Then, as in the video:

```bash
python tools/make_bpmn.py process/to_be_intake.json process/to_be_intake.bpmn
python tools/check_bpmn.py --xsd xsd process/to_be_intake.bpmn
```

## 2. Matrix

```bash
python tools/value_risk_matrix.py analysis/use_cases.csv analysis/value_risk_matrix.md
```

## 3. Tests

```bash
pytest -q
```
