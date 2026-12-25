# Dockerfiles, Multi-Stage Builds and Runtime Security: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Write a Dockerfile you would accept in a code review: small, cached, non-root, healthy, locked, scanned, and checked by tests.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The naive Dockerfile and app at the start of the demo |
| `Dockerfile, .dockerignore` | The production version |
| `run-hardened.sh` | Hardened docker run |
| `app/, pyproject.toml, uv.lock` | The app and its locked dependencies |
| `tests/` | App tests and Dockerfile policy tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Containers Explained: Images, Layers, Volumes and Networks" (images, layers)
- Docker Desktop (or Docker Engine) installed
- The lecture "Build, Test, Review and Version a Production-Ready Service" (uv)

## Setup
1. Install Docker Desktop (or Docker Engine) and uv.
2. Optional without Docker: `uv sync` and `uv run pytest -q`.

## Steps (same order as the video)
1. Build the starter image and note its size.
2. Read the production Dockerfile stage by stage.
3. Build it; compare sizes and layers.
4. Change app code and rebuild to see the cache.
5. Run it hardened; call the API; check the user.
6. Scan both images with Trivy pinned by digest (or Docker Scout) and compare.
7. Run the tests.

## Expected output
```
$ docker build -t summary-api:naive .     (in starter/)
 1 warning found (use docker --debug to expand):
 - JSONArgsRecommended: JSON arguments recommended for CMD to prevent unintended behavior related to OS signals (line 7)
$ docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32da... < starter/Dockerfile
-:2 DL3007 warning: Using latest is prone to errors if the image will ever update. Pin the version explicitly to a release tag
-:5 DL3013 warning: Pin versions in pip. Instead of `pip install <package>` use `pip install <package>==<version>` or `pip install --requirement <requirements file>`
-:5 DL3042 warning: Avoid use of cache directory with pip. Use `pip install --no-cache-dir <package>`
-:7 DL3025 warning: Use arguments JSON notation for CMD and ENTRYPOINT arguments
$ docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32da... < Dockerfile
(no findings)
$ docker images        (sizes change as the base images are updated)
IMAGE                          ID             DISK USAGE   CONTENT SIZE
summary-api:naive              bb571fa00a4a       1.68GB          435MB
paddymaddy/summary-api:1.0.0   2e51f9d72ca5        201MB         48.7MB
$ docker build -t paddymaddy/summary-api:1.0.1 .     (after a one-line code change)
#12 [build 4/5] RUN --mount=type=cache,target=/root/.cache/uv ... uv sync --locked --no-dev --no-install-project
#12 CACHED
#13 [build 5/5] COPY app ./app
#16 [runtime 4/4] COPY --from=build --chown=app:app /app /app
$ docker ps
IMAGE                          STATUS                    PORTS
paddymaddy/summary-api:1.0.0   Up 37 seconds (healthy)   0.0.0.0:8000->8000/tcp
$ curl -s localhost:8000/health
{"status":"ok","version":"1.0.0"}
$ curl -s -X POST localhost:8000/summarize ...
{"summary":"The VPN profile expired on Sunday night. 37 users were disconnected every few minutes.","chars_in":139}
$ docker exec summary-api id
uid=10001(app) gid=10001(app) groups=10001(app)
$ docker exec summary-api sh -c 'touch /app/x'
touch: cannot touch '/app/x': Read-only file system
$ docker run --rm -v "$PWD:/work" aquasec/trivy:0.76.2@sha256:8f6b... image --input /work/summary-api.tar --severity HIGH,CRITICAL --scanners vuln
/work/summary-api.tar (debian 13.8)
===================================
Total: 54 (HIGH: 54, CRITICAL: 0)
Python (python-pkg)
===================
Total: 5 (HIGH: 5, CRITICAL: 0)
(the naive image: 197 HIGH, 3 CRITICAL; counts change daily)
$ pytest -q
9 passed
```

## Troubleshooting
- error: Failed to parse uv.lock / lockfile needs to be updated -> You changed pyproject.toml: run `uv lock` and rebuild
- OSError: [Errno 30] Read-only file system -> With --read-only, write only to the tmpfs (/tmp) or a volume
- Container is 'unhealthy' -> The health check calls 127.0.0.1:8000 inside the container: make sure uvicorn listens on 0.0.0.0:8000
- Ctrl+C does not stop the container quickly -> Use exec-form CMD (JSON array) so uvicorn is PID 1 and receives SIGTERM

## Try it yourself
- Switch the runtime stage to a Docker Hardened Image (dhi.io/python:3.13) and compare the scan.
- Build for linux/amd64 and linux/arm64 with `docker buildx build --platform ...`.
- Add an SBOM and provenance attestation (`--sbom=true --provenance=mode=max`).

## What this lab covers
Write a Dockerfile you would accept in a code review: small, cached, non-root, healthy, locked, scanned, and checked by tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Naive image (starter/)
2. Lint the Dockerfiles (hadolint, pinned by digest)
3. Production image
4. Without Docker
5. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
