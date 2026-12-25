# A GitHub Actions Build, Test, Scan and Deploy Pipeline: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. What the test job runs

```bash
uv sync --locked
uv run ruff check .
uv run pytest -q --junitxml=junit.xml
```

## 2. What the scan job runs

```bash
uv export --no-dev --no-hashes --format requirements.txt -o requirements.lock.txt
uvx pip-audit -r requirements.lock.txt --strict
```

## 3. Lint the workflow file (actionlint, pinned by digest)

```bash
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12@sha256:b1934ee5f1c509618f2508e6eb47ee0d3520686341fec936f3b79331f9315667 -color .github/workflows/ci-cd.yml
```

## 4. Push to GitHub

```bash
git add . ; git commit -m "ci: build, test, scan, deploy"
git push origin main
gh run watch
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `docker run ... -v "$PWD:/repo"`: `-v "${PWD}:/repo"`. PowerShell parses $PWD: as a scoped variable.
