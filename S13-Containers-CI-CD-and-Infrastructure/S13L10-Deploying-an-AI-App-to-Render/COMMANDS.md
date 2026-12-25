# Deploying an AI App to Render, Railway, Replit and HF Spaces: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.


**Also run (PowerShell: curl is Invoke-WebRequest, and inline JSON loses its quotes; use curl.exe and pipe the body):**

```
curl.exe -s localhost:8000/health ; '{"text":"VPN drops on home wifi"}' | curl.exe -s -X POST localhost:8000/triage -H "content-type: application/json" -d "@-"
```


**Also run (Requirements-dev.txt only installs the API tools; the Space needs gradio (hf-space/requirements.txt) before app.py and gradio_client can run):**

```
pip/uv: uv pip install -r hf-space/requirements.txt  first; then cd hf-space; python app.py
```

## 1. Local

```bash
uv venv
uv pip install -r requirements-dev.txt
# Use this instead: pwsh: .\.venv\Scripts\Activate.ps1; uvicorn api.main:app --port 8000 (On Windows the venv is not activated in a new terminal, so uvicorn is not found until the virtual environment is activated (.venv\Scripts\Activate.ps1))
# (bash form, not for Windows PowerShell) uvicorn api.main:app --port 8000
pytest -q
```

## 2. Hugging Face Space

```bash
git clone https://huggingface.co/spaces/paddymaddy/triage-desk
Copy-Item hf-space\* triage-desk\ ; cd triage-desk
git add . && git commit -m "Triage desk" && git push
```

## 3. Render

```bash
git push origin main   # Blueprint redeploys on every commit (autoDeployTrigger: commit)
```

## 4. Railway

```bash
npm i -g @railway/cli
railway login
railway link
railway config plan
railway config apply
```
