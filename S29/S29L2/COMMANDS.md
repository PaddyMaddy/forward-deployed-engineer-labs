# SSO with Microsoft Entra ID and JWT Validation: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Local (no tenant)

```bash
python demo_tokens.py
pytest -q
```

## 2. Real tenant

```bash
uvicorn api.main:app --port 8000
python get_token_msal.py
```
