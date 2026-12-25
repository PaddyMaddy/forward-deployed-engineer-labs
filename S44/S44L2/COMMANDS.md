# Fixing Build, Tests and CVEs, Then Containers and a CI/CD Pipeline: Commands

Every command shown in the video, in order. Run them inside the `final` folder of these exercise files (in your own copy: the `starter` folder).

## 0. Set up (Python tools and tests)

macOS / Linux (bash):

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

## 1. Build and test (.NET 11 SDK)

```bash
dotnet build eShop.Catalog.slnx
dotnet test eShop.Catalog.slnx
```

## 2. Vulnerability gate

macOS / Linux (bash):

```bash
mkdir -p out
dotnet list eShop.Catalog.slnx package --vulnerable --include-transitive --format json > out/vulnerable.json
python tools/cve_gate.py out/vulnerable.json --fail-on high
python tools/cve_gate.py data/vulnerable-before-sample.json
```

Windows (PowerShell):

```powershell
mkdir out -Force
dotnet list eShop.Catalog.slnx package --vulnerable --include-transitive --format json | Out-File -Encoding utf8 out/vulnerable.json
python tools/cve_gate.py out/vulnerable.json --fail-on high
python tools/cve_gate.py data/vulnerable-before-sample.json
```

Notes:
- `out/` does not exist in the exercise files: create it first (the CI workflow does the same with `mkdir -p out`).
- In Windows PowerShell 5.1, `>` writes UTF-16, and `cve_gate.py` then stops with a UnicodeDecodeError. Use `| Out-File -Encoding utf8` as above (PowerShell 7 and bash write UTF-8 with `>`).
- After the fix step, run the gate on the after report: `python tools/cve_gate.py data/vulnerable-after-sample.json`.

## 3. Container

/healthz includes the database, so give the container a SQL Server it can reach. Without one it answers Unhealthy.

```bash
docker build -t eshop-catalog:local .
docker run --rm -p 8080:8080 -e ConnectionStrings__CatalogDb="<your connection string>" eshop-catalog:local
```

## 4. Tests

```bash
pytest -q
```

(Still inside `final`. In Windows PowerShell 5.1 `cd final && pytest -q` is an error: run `cd final`, then `pytest -q`.)
