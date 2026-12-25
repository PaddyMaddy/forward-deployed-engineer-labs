# Dockerfiles, Multi-Stage Builds and Runtime Security: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Naive image (starter/)

```bash
cd starter
docker build -t summary-api:naive .
docker images summary-api
cd ..
```

## 2. Lint the Dockerfiles (hadolint, pinned by digest)

```bash
docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd60b7b7e3fbfc65e1383b9b5e25c9bfd7b8536de7a539fe68a12d < starter/Dockerfile
docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd60b7b7e3fbfc65e1383b9b5e25c9bfd7b8536de7a539fe68a12d < Dockerfile
```

## 3. Production image

```bash
docker build -t paddymaddy/summary-api:1.0.0 .
docker images paddymaddy/summary-api
docker history paddymaddy/summary-api:1.0.0
$env:MSYS_NO_PATHCONV=1; & "C:\Program Files\Git\bin\bash.exe" run-hardened.sh
curl.exe -s localhost:8000/health
curl -s -X POST localhost:8000/summarize -H 'content-type: application/json' -d '{"text":"Weekly note.\n\nThe VPN profile expired on Sunday night. 37 users were disconnected every few minutes. Removing the profile fixed every case.","sentences":2}'
docker exec summary-api id
docker exec summary-api sh -c 'touch /app/x'   # fails: read-only root filesystem
docker save paddymaddy/summary-api:1.0.0 -o summary-api.tar
docker run --rm -v "$PWD:/work" aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb image --input /work/summary-api.tar --severity HIGH,CRITICAL --scanners vuln
docker save summary-api:naive -o naive.tar
docker run --rm -v "$PWD:/work" aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb image --input /work/naive.tar --severity HIGH,CRITICAL --scanners vuln
docker scout quickview paddymaddy/summary-api:1.0.0   # alternative if you are signed in to Docker Desktop
```

## 4. Without Docker

```bash
uv sync
uv run pytest -q
uv run uvicorn app.main:app --port 8000
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd... < starter/Dockerfile`: `Get-Content starter\Dockerfile | docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd60b7b7e3fbfc65e1383b9b5e25c9bfd7b8536de7a539fe68a12d`. PowerShell has no < input redirection; pipe the file in with Get-Content.
- Instead of `docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd... < Dockerfile`: `Get-Content Dockerfile | docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd60b7b7e3fbfc65e1383b9b5e25c9bfd7b8536de7a539fe68a12d`. PowerShell has no < input redirection; pipe the file in with Get-Content.
- Instead of `curl -s -X POST localhost:8000/summarize -H 'content-type: application/json' -d '{"text":...}'`: '{"text":"Weekly note.\n\nThe VPN profile expired on Sunday night. 37 users were disconnected every few minutes. Removing the profile fixed every case.","sentences":2}' | curl.exe -s -X POST localhost:8000/summarize -H "content-type: application/json" -d "@-". In PowerShell curl is Invoke-WebRequest and its quoting breaks JSON; use curl.exe and pipe the JSON body in.
- Instead of `docker run --rm -v "$PWD:/work" aquasec/trivy:0.76.2@sha256:8f6bb947dbc5... image --input /work/summary-api.tar ...`: `docker run --rm -v "${PWD}:/work" aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb image --input /work/summary-api.tar --severity HIGH,CRITICAL --scanners vuln`. In PowerShell "$PWD:/work" is read as a drive-qualified variable; write ${PWD}.
