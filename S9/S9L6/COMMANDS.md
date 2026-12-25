# Securing a FastAPI Service with OAuth2, JWT and API Keys: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.


**Also run:**

```
read -rsp 'Password: ' PW; then the same request with -d username=viewer --data-urlencode "password=$PW"
```

## 1. Run

```bash
export JWT_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(48))")
fastapi dev app/main.py
```

## 2. Log in and call

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/v1/auth/token -d 'username=viewer&password=Viewer 2026 demo' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
curl -i http://127.0.0.1:8000/v1/tickets -H "Authorization: Bearer $TOKEN"
curl -i -X POST http://127.0.0.1:8000/v1/tickets -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"title":"New printer"}'
curl -X POST http://127.0.0.1:8000/v1/auth/logout -H "Authorization: Bearer $TOKEN"
curl http://127.0.0.1:8000/v1/me -H "Authorization: Bearer $TOKEN"
```

## 3. Test

```bash
pytest -q
```
