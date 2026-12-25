# Volumes, Networks, Registries and Docker Compose: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start

```bash
& "C:\Program Files\Git\bin\bash.exe" make_secret.sh   (with the fixed make_secret.sh)
docker compose up --build -d
docker compose ps
```

## 2. Use it

```bash
curl -s -X POST localhost:8000/jobs -H 'content-type: application/json' -d '{"text":"Weekly note.\n\nThe VPN profile expired on Sunday night. 37 users were disconnected every few minutes. Removing the profile fixed it."}'
curl.exe -s localhost:8000/jobs/$id
docker compose logs worker
```

## 3. Volumes and networks

```bash
docker compose down
docker compose up -d
docker volume ls
docker compose exec worker python -c "import socket; socket.create_connection(('example.com', 443), 3)"
```

## 4. Develop

```bash
docker compose watch
```

## 5. Registries

```bash
bash registry.sh
```

## 6. Clean up (deletes the data volumes)

```bash
docker compose down --volumes
```

## 7. Tests without Docker

```bash
uv sync
uv run pytest -q
```
