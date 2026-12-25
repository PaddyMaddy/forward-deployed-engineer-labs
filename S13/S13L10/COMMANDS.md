# Deploying an AI App to Render, Railway, Replit and HF Spaces: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Local

```bash
uv venv
uv pip install -r requirements-dev.txt
pwsh: .\.venv\Scripts\Activate.ps1; uvicorn api.main:app --port 8000
pytest -q
```

## 2. Hugging Face Space

```bash
git clone https://huggingface.co/spaces/paddymaddy/triage-desk
cp hf-space/* triage-desk/ && cd triage-desk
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
