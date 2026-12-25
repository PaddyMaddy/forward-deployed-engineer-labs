# Query Rewriting, Multi-Query, Reranking and Compression: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt "tokenizers<0.22"
```

## 2. Run (in final/ or in starter/ after you finish the TODOs)

```bash
python compare.py --show "What's the daily food allowance on a business trip abroad?"
python compare.py
pytest -q
```

## 3. Optional: a real model instead of the offline stand-in

```bash
uv pip install langchain langchain-openai
export OPENAI_API_KEY=<your key>
export LLM_MODEL=openai:gpt-6-luna
python compare.py
```
