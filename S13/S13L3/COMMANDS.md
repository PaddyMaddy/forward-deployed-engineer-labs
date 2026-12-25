# Volumes, Networks, Registries and Docker Compose: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start

```bash
bash make_secret.sh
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

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `bash make_secret.sh`: & "C:\Program Files\Git\bin\bash.exe" make_secret.sh   (with the fixed make_secret.sh). On Windows bash is the WSL launcher; Git bash runs the script.
- Instead of `make_secret.sh: python3 -c "import secrets; ..."`: `python -c "import secrets; print(secrets.token_urlsafe(24))" > secrets/db_password.txt`.
- Instead of `curl -s -X POST localhost:8000/jobs -H 'content-type: application/json' -d '{"text":...}'`: `$r = '{"text":"Weekly note.\n\nThe VPN profile expired on Sunday night. 37 users were disconnected every few minutes. Removing the profile fixed it."}' | curl.exe -s -X POST localhost:8000/jobs -H "content-type: application/json" -d "@-"; $r; $id = ($r | ConvertFrom-Json).id`. PowerShell: curl is Invoke-WebRequest and its quoting breaks JSON; use curl.exe, pipe the body in, and keep the id in $id for the next command.
- Add this step: `docker compose exec api python -c "import socket; socket.create_connection(('db', 5432), 3); print('api to db:5432 ok')"`. The video shows the api reaching db on 5432, but COMMANDS.md has only the worker test; this command was added for the demo.
