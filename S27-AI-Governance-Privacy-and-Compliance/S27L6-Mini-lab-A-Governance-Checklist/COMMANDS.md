# A Governance Checklist and Data-Flow Record: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Evidence and report

```powershell
python collect_evidence.py
python build_record.py --checklist starter/governance/checklist.yaml
python build_record.py
pytest -q tests
```
