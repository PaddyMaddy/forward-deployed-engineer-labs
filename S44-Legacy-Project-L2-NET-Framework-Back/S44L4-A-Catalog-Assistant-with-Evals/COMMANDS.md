# A Catalog Assistant with Evals and SSO for Back-Office Users: Commands

Every command shown in the video, in order. Run them inside the `final` folder of these exercise files (in your own copy: the `starter` folder).

## 0. Set up

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
uv pip install uvicorn
```

Windows PowerShell:

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
uv pip install uvicorn
```

(`uvicorn` is needed only for step 1; requirements.txt does not include it.)

## 1. Run the API

```bash
uvicorn assistant.app:app --port 9944
```

Without a token every call returns 401 `sign in required`. Stop it with Ctrl+C.

## 2. Sign-in rules and evals

```bash
python -m assistant.try_sso
python -m assistant.evals
```

## 3. Real tenant (optional)

Set your tenant and audience, then call the API with an access token from your app registration (requested for `api://eshop-catalog-assistant/.default`):

```bash
export ENTRA_TENANT_ID=<your tenant ID>
export ENTRA_AUDIENCE=api://eshop-catalog-assistant
uvicorn assistant.app:app --port 9944
```

Windows PowerShell:

```powershell
$env:ENTRA_TENANT_ID = "<your tenant ID>"
$env:ENTRA_AUDIENCE = "api://eshop-catalog-assistant"
uvicorn assistant.app:app --port 9944
```

## 4. Tests

```bash
pytest -q
```

(In Windows PowerShell 5.1, `cd final && pytest -q` is an error: run `cd final`, then `pytest -q`.)
