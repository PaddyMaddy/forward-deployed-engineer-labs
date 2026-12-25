# Deploying to Azure, Mapping to AWS, and the Database Cutover: Commands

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

## 1. Deploy (needs Azure)

```bash
az login
az group create -n rg-eshop-prod -l eastus
az deployment group create -g rg-eshop-prod -f infra/main.bicep -p infra/main.parameters.json -p imageTag=<sha>
```

Notes:
- Put your own registry name and the object ID of your SQL admin group in `infra/main.parameters.json` first.
- The registry must already exist and hold the image `eshop-catalog:<sha>` (the template refers to it, it does not create it).
- To preview the changes without touching anything: `az deployment group what-if` with the same options.

## 2. Cutover rehearsal

```bash
python tools/db_cutover.py --rehearse
python tools/db_cutover.py --rehearse --break-copy
```

(The rehearsal writes its SQLite files to `out/cutover/`. The second command ends in ROLLBACK and exits with code 1, as intended.)

## 3. Tests

```bash
pytest -q
```

(Still inside `final`. In Windows PowerShell 5.1 `cd final && pytest -q` is an error: run `cd final`, then `pytest -q`.)
