# Cost Monitoring, Model Routing and Graceful Degradation: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Run

```powershell
python simulate_day.py
python simulate_day.py --outage 3-25
pytest -q tests
```

## 3. LiteLLM proxy (needs provider keys)

```powershell
uv pip install "litellm[proxy]>=1.83.0"
litellm --config config/litellm_config.yaml --port 4000
```
