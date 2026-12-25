# Scope and Cost an AI Automation with a Pilot Plan: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. TO-BE process map

```bash
python tools/make_bpmn.py final/process/to_be_priorauth.json final/process/to_be_priorauth.bpmn
python tools/check_bpmn.py final/process/to_be_priorauth.bpmn
```

## 2. Estimate and cost model

```bash
python final/model/estimate.py final/model/estimate.csv final/model/day_rates.csv
python final/model/cost_model.py final/model/assumptions.csv out
```

## 3. RAID log

```bash
python tools/raid_report.py final/raid/raid_log.csv 2027-04-21
```

## 4. Pilot plan check (your starter first, then the reference)

```bash
python tools/check_plan.py starter/pilot_plan.md
python tools/check_plan.py final/pilot_plan.md
```

## 5. Tests

```bash
pytest -q
```
