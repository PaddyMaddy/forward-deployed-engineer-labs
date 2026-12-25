# AWS Transform for Mainframe, .NET, VMware and Agentic Factories: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Mainframe input

```bash
python get_carddemo.py
python prepare_mainframe_input.py carddemo/app
```

## 2. Check extracted rules

```bash
python verify_extracted_rules.py samples/transform_rules_sample.csv carddemo/app/cbl
```

## 3. VMware waves

```bash
python vmware/plan_waves.py vmware/rvtools_vinfo_sample.csv
```

## 4. Tests

```bash
pytest -q
```
