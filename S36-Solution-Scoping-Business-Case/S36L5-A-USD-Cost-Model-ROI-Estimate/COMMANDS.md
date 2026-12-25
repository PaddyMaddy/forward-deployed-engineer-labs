# A USD Cost Model, ROI, Estimate and Executive Narrative: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Estimate

```bash
python model/estimate.py model/estimate.csv model/day_rates.csv
```

## 2. Cost model and workbook

```bash
python model/cost_model.py model/assumptions.csv out
```

## 3. The common error: every claim from month one (no adoption ramp)

```bash
python model/cost_model.py model/assumptions_day_one.csv out/day_one
```

## 4. Tests

```bash
pytest -q
```
