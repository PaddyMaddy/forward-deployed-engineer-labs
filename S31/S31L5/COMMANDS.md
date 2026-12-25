# Parallel Run, Equivalence Checks and Traffic Shifting: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files, in Windows PowerShell.

## 1. Replay

```powershell
$env:HIDE_PAID=1; python replay.py
Remove-Item Env:HIDE_PAID
python replay.py
```

## 2. Live (three terminals)

```powershell
uvicorn legacy_monolith:app --port 8101
$env:LEGACY_URL='http://127.0.0.1:8101'; uvicorn invoice_service:app --port 8102
python parallel_run.py --port 8100
curl.exe http://127.0.0.1:8100/_stats
```

## 3. Tests

```powershell
pytest -q
```
