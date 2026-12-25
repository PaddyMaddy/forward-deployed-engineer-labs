# Putting nginx in Front of an App as a Reverse Proxy: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start

```bash
docker compose up -d --build
docker compose exec proxy nginx -t
```

## 2. Try it

```bash
curl -s localhost:8080/health
curl -s localhost:8080/api/whoami
curl -s localhost:8000/health; echo $?
curl -s -i localhost:8080/nope
docker compose logs proxy | tail -3
docker compose logs app | grep request_id
```

## 3. Stop

```bash
docker compose down
```

## 4. Tests

```bash
pip install -r requirements-dev.txt
cd app && pytest -q
```
