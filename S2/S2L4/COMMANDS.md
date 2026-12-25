# Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Budgets (after signing in to each CLI)

```bash
cd budgets
bash create_budgets.sh
```

## 2. Mock ServiceNow (fallback)

```bash
uv pip install -r requirements.txt
uvicorn mock_servicenow:app --port 8081
```

## 3. Check the sandboxes (second terminal)

```bash
cp .env.example .env   # then edit .env
python sandbox_check.py
pytest -q
```
