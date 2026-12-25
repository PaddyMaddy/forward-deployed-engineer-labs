# AI Code Archaeology: Call Graphs, Business Rules, Verified Docs: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Get the source

```bash
python get_carddemo.py
```

## 2. Analyze

```bash
python -m archaeology.cobol_scan carddemo/app --out out
python -m archaeology.rules carddemo/app/cbl/CBTRN02C.cbl
python -m archaeology.verify_docs docs/CBTRN02C_ai_draft.md carddemo/app/cbl
```

## 3. Tests

```bash
pytest -q
```
