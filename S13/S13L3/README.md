# Volumes, Networks, Registries and Docker Compose: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Docker, Docker Compose, Docker Hub/ECR as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run an AI service as several cooperating containers and handle the parts that bite in real projects: data that must survive, networks that must stay private, start order, secrets and registries.

## What's inside
| Folder / file | What it is |
|---|---|
| `compose.yaml` | The whole stack |
| `app/` | API and worker code |
| `Dockerfile, pyproject.toml, uv.lock` | The image |
| `make_secret.sh, registry.sh` | Secret file and registry pushes |
| `tests/` | App and Compose policy tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Dockerfiles, Multi-Stage Builds and Runtime Security"
- Docker Desktop; for ECR an AWS account, for GHCR a GitHub account

## Setup
1. Install Docker Desktop.
2. Run `bash make_secret.sh` once (creates secrets/db_password.txt, git-ignored).

## Steps (same order as the video)
1. Read compose.yaml from top to bottom.
2. Start the stack and check `docker compose ps`.
3. Create a job and read its result.
4. Restart the stack and see the data survive.
5. Prove the backend network is private.
6. Try compose watch.
7. Push the image (optional).
8. Run the tests.

## Expected output
```
$ bash make_secret.sh && docker compose up --build -d
 Volume paddymaddy-summary_redis-data Created
 Volume paddymaddy-summary_pg-data Created
 Network paddymaddy-summary_backend Created
 Network paddymaddy-summary_frontend Created
 Container paddymaddy-summary-db-1 Healthy
 Container paddymaddy-summary-redis-1 Healthy
 Container paddymaddy-summary-api-1 Started
 Container paddymaddy-summary-worker-1 Started
 Container paddymaddy-summary-worker-2 Started
$ docker compose ps
NAME                          SERVICE   STATUS                    PORTS
paddymaddy-summary-api-1      api       Up 20 seconds (healthy)   0.0.0.0:8000->8000/tcp
paddymaddy-summary-db-1       db        Up 26 seconds (healthy)   5432/tcp
paddymaddy-summary-redis-1    redis     Up 26 seconds (healthy)   6379/tcp
paddymaddy-summary-worker-1   worker    Up 20 seconds             8000/tcp
paddymaddy-summary-worker-2   worker    Up 20 seconds             8000/tcp
$ curl -s -X POST localhost:8000/jobs ...
{"id":"014404e61a4547f58a1c2e2e478032e2","status":"queued"}
$ curl -s localhost:8000/jobs/014404e61a4547f58a1c2e2e478032e2
{"id":"014404e61a4547f58a1c2e2e478032e2","status":"done","summary":"The VPN profile expired on Sunday night. 37 users were disconnected every few minutes."}
$ docker compose logs worker
worker-2  | worker ready
worker-1  | worker ready
worker-1  | done 014404e61a4547f58a1c2e2e478032e2
$ docker compose down && docker compose up -d     (then the same GET: still "done")
$ docker volume ls
DRIVER    VOLUME NAME
local     paddymaddy-summary_pg-data
local     paddymaddy-summary_redis-data
$ docker compose exec worker python -c "import socket; socket.create_connection(('example.com', 443), 3)"
socket.gaierror: [Errno -3] Temporary failure in name resolution
$ docker compose watch      (then edit app/main.py)
Watch enabled
Syncing service "api" after 2 changes were detected
 Container paddymaddy-summary-api-1 Restarting
 Container paddymaddy-summary-api-1 Started
$ pytest -q
6 passed
(ids and times differ on every run)
```

## Troubleshooting
- secret "db_password" file not found -> Run `bash make_secret.sh` first
- api exits: connection refused to db -> Keep `depends_on: condition: service_healthy`; the database needs a few seconds on first start
- PostgreSQL 18 container fails after upgrading from 17 with the old volume path -> 18 images store data under /var/lib/postgresql/18/docker: mount the volume at /var/lib/postgresql and migrate with pg_upgrade or dump/restore
- denied: requested access to the resource is denied (push) -> Log in to that registry and use your own namespace
- PermissionError: [Errno 13] Permission denied: '/run/secrets/db_password' -> Compose mounts a file secret with the file's own permissions: make it readable (make_secret.sh sets 644 inside a 700 folder)
- redis.exceptions.TimeoutError: Timeout reading from redis:6379 in the worker -> redis-py 8 defaults to a 5 s socket timeout; set socket_timeout above the BRPOP wait (queue.py uses 15 s)
- Image scanning in registry.sh -> AWS is moving this setting from the single repository to the whole registry; for a new setup, configure scanning at registry level

## Try it yourself
- Add a `profiles: [tools]` service with pgAdmin that only starts with `--profile tools`.
- Scale workers with `docker compose up -d --scale worker=4` and watch the queue drain.
- Back up the pg-data volume with `docker run --rm -v ... alpine tar`.

## What this lab covers
Run an AI service as several cooperating containers and handle the parts that bite in real projects: data that must survive, networks that must stay private, start order, secrets and registries.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start
2. Use it
3. Volumes and networks
4. Develop
5. Registries
6. Clean up (deletes the data volumes)
7. Tests without Docker
8. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Registry pushes need real accounts and tokens

See `CHANGES.md` for what was corrected compared with the first version of these files.
