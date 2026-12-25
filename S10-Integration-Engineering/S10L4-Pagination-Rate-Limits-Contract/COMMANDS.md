# Pagination, Rate Limits, Contract Tests and Credential Rotation: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
uv venv
uv pip install -r requirements.txt
Copy-Item secrets\partner.example.json secrets\partner.json
```

## 2. Mock partner API (terminal 1)

```bash
uvicorn partner_api:app --port 9010
```

## 3. Postman collection from the command line (needs Node.js)

```bash
npx newman run postman/partner-api.postman_collection.json -e postman/local.postman_environment.json
```

## 4. Client (terminal 2)

```bash
python sync_customers.py --limit 4
python rotate_credentials.py --old-secret-id sec_1
curl.exe -s -X POST http://127.0.0.1:9010/oauth/token -d grant_type=client_credentials -d client_id=paddymaddy-integration -d client_secret=sample-secret-v1
python sync_customers.py
```

## 5. Tests

```bash
pytest -q
```
