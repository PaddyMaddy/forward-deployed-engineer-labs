# Prompt Patterns, Sampling Settings, Model Choice and Token Cost: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
cp .env.example .env   # then fill only the keys you have
```

## 2. Local runs (no keys)

```bash
python tokens_and_cost.py
python sampling_lab.py
pytest -q
```

## 3. Compare providers

```bash
python compare.py few-shot
python compare.py zero-shot
python compare.py "plan then answer"
```

With your own keys in `.env`:

```bash
uv run --env-file .env python compare.py few-shot
```

Your own pattern (the name you gave it in patterns.py):

```bash
python tokens_and_cost.py "<your pattern>"
uv run --env-file .env python compare.py "<your pattern>"
```

## 4. Exact token counts (optional)

```bash
curl https://api.anthropic.com/v1/messages/count_tokens -H "Authorization: Bearer $ANTHROPIC_API_KEY" -H "anthropic-version: 2026-10-21" -H "content-type: application/json" -d '{"model":"claude-haiku-5-5","messages":[{"role":"user","content":"VPN drops every few minutes"}]}'
```

## 5. Ollama (optional)

```bash
ollama pull qwen3.5:2b
ollama serve
```
