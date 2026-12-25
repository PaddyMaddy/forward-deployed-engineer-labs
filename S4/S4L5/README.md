# Putting nginx in Front of an App as a Reverse Proxy: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match curl, dig, openssl, nginx as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run an app behind nginx the way customers do in production and see exactly which headers the app receives.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | The FastAPI app |
| `nginx/` | nginx reverse proxy config |
| `docker-compose.yml` | Two services: app and proxy |
| `requirements-dev.txt` | Packages for the tests (httpx2: the HTTP client FastAPI's TestClient now uses) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Docker from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"

## Setup
1. Start Docker Desktop.
2. Open this folder in a terminal.

## Steps (same order as the video)
1. Read `app/main.py`, `nginx/default.conf` and `docker-compose.yml`.
2. Run `docker compose up -d --build` and `docker compose exec proxy nginx -t`.
3. Call the URLs in COMMANDS.md.
4. Change `proxy_read_timeout` and reload: `docker compose exec proxy nginx -s reload`.
5. Stop with `docker compose down`.

## Expected output
```
$ docker compose exec proxy nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ curl -s localhost:8080/health
{"status":"ok"}
$ curl -s localhost:8080/api/whoami
{"client_seen_by_app":"172.18.0.1","x_forwarded_for":"172.18.0.1","x_real_ip":"172.18.0.1","x_forwarded_proto":"http","host":"localhost","x_request_id":"d2c2948cf724d3b18537dfc8cee7cf8a"}
$ curl -s -i localhost:8080/nope
HTTP/1.1 404 Not Found
Server: nginx/1.29.8
Content-Type: application/json
Content-Length: 21

{"error":"not found"}

(your request ID and the Docker network addresses will differ; this sample was recorded with nginx 1.29.8, so your Server line shows a 1.30 version)
```

## Troubleshooting
- 502 Bad Gateway -> The app container is not up or the upstream port is wrong: `docker compose ps`, `docker compose logs app`
- nginx -t: unknown directive -> A typo in default.conf; the error names the line

## Try it yourself
- Add a second app replica and load-balance with two `server` lines.
- Add rate limiting with `limit_req_zone`.

## What this lab covers
Run an app behind nginx the way customers do in production and see exactly which headers the app receives.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start
2. Try it
3. Stop
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
