# A Containerized AI App with a CI/CD Deployment Pipeline: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Local checks (same as CI)

```bash
uv sync --locked
uv run ruff check .
uv run pytest -q
uv export --no-dev --no-hashes --format requirements.txt > requirements.lock.txt
uvx pip-audit -r requirements.lock.txt --strict
```

## 2. Local container

```bash
docker compose up --build -d
docker compose ps
curl.exe -s localhost:8000/health
```

## 3. Lint the pipeline (actionlint, pinned by digest)

```bash
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12@sha256:b1934ee5f1c509618f2508e6eb47ee0d3520686341fec936f3b79331f9315667 -color .github/workflows/pipeline.yml
```

## 4. AWS side

```bash
cd infra/terraform
terraform init
terraform fmt -check
terraform validate
terraform plan -out=tfplan
terraform apply tfplan
terraform output role_arn
```

## 5. Ship

```bash
git push origin main
gh run watch
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:...`: `docker run --rm -v "${PWD}:/repo" -w /repo rhysd/actionlint:1.7.12@sha256:b1934ee5f1c509618f2508e6eb47ee0d3520686341fec936f3b79331f9315667 -color .github/workflows/pipeline.yml`. PowerShell reads $PWD:/repo as a drive-qualified variable; ${PWD} is needed.
- Instead of `python3 -c "import urllib.parse; print(urllib.parse.quote(..., safe=''))"`: `python -c "import urllib.parse; print(urllib.parse.quote('ghcr.io/paddymaddy/summary-api:sha-3f2a9c1', safe=''))"`. Python3 does not exist on Windows (it is a Store shortcut); python runs the same code.
