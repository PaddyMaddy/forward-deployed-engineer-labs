# Structured Outputs, Streaming, Parsing Errors and Guardrails: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install -r requirements.txt
```

## 2. Offline

```bash
pytest -q test_outputs.py -k structured -s   # -s shows the request bodies
python demo.py
pytest -q
```

## 3. Live (needs keys)

```bash
python -c "from structured import *; print(openai_triage('VPN drops for the whole Denver office'))"
python -c "from structured import *; print(anthropic_triage('VPN drops for the whole Denver office'))"
python -c "from structured import *; print(gemini_triage('VPN drops for the whole Denver office'))"
python -c "from streaming import stream_anthropic; text, usage = stream_anthropic('Give one first step for a VPN that keeps dropping'); print(usage)"
```
