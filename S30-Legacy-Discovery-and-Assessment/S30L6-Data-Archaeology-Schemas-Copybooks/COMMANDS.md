# Data Archaeology: Schemas, Copybooks and Batch Jobs: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Get the source

```bash
python get_carddemo.py
```

## 2. Run

```bash
python data_archaeology.py
python -m archaeology.copybook carddemo/app/cpy/CVTRA05Y.cpy
python -m archaeology.jcl carddemo/app/jcl/TRANREPT.jcl carddemo/app/cbl
```

## 3. Tests

```bash
pytest -q
```
