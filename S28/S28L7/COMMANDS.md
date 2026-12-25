# An AI App Calling Enterprise APIs in an ERP Workflow: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start the four systems

```powershell
.\start_lab.ps1
```

## 2. Run the workflow (second terminal)

```powershell
python credit_review_agent.py
python credit_review_agent.py --apply
python credit_review_agent.py --apply
```

## 3. Tests

```powershell
pytest -q
```
