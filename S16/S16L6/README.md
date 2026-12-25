# Prompt Patterns, Sampling Settings, Model Choice and Token Cost: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenAI, Anthropic and Gemini APIs; Groq; Ollama as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Write prompts that give reliable, parseable answers, understand what sampling settings do, and choose a model on quality, speed and cost.

## What's inside
| Folder / file | What it is |
|---|---|
| `providers.py` | One interface over OpenAI, Anthropic, Gemini, Groq, Ollama and a local model |
| `local_model.py` | Local SmolLM2 generation and next-token table |
| `patterns.py` | Four prompt patterns for the same ticket |
| `prices.yaml` | Prices per million tokens, dated, with sources |
| `tokens_and_cost.py` | Token counts and monthly cost |
| `sampling_lab.py` | Temperature and top_p on a real local model |
| `compare.py` | Same prompt on every provider: check, tokens, latency, cost |
| `samples/` | Sample answers for openai (used when no key is set) |
| `.env.example` | Where your keys go (placeholders only) |
| `test_playground.py` | Offline tests (mocked HTTP) |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Running a Transformer and Visualizing Attention", "Prompt Engineering: Anatomy, System Prompts and Prompting Patterns" (prompting theory)
- Optional: API keys from the lecture "Storing LLM Keys Safely and Capping API Spend" (OpenAI, Anthropic, Gemini, Groq) and Ollama installed with `ollama pull qwen3.5:2b`

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `uv pip install -r requirements.txt`.
4. Optional: copy `.env.example` to `.env` and add the API keys you have; without keys compare.py uses the sample answers. The scripts do not read `.env` themselves: run `uv run --env-file .env python compare.py few-shot`.

## Steps (same order as the video)
1. Run `python tokens_and_cost.py`.
2. Run `python sampling_lab.py`.
3. Run `pytest -q`.
4. Run `python compare.py few-shot` and `python compare.py zero-shot`.
5. Optional: install Ollama, pull qwen3.5:2b and rerun compare.py.

## Expected output
```
Monthly cost for 30,000 tickets, few-shot prompt (181 in + 40 out tokens each), prices of 2026-11-30:
  openai/gpt-6.2-sol                           $   22.86
  anthropic/claude-haiku-5-5                   $    1.14
  gemini/gemini-3.5-flash-lite                 $    4.63
  groq/openai/gpt-oss-20b                      $    0.77
...
Next-token probabilities after 'The VPN outage was caused by a' (top 5):
  T=0.2  ' combination':0.90  ' malware':0.03 ...
  T=1.5  ' combination':0.02  ' malware':0.01 ...

pattern: few-shot   (rows marked SAMPLE when no key is set)
openai     gpt-6.2-sol              PASS         188   24  0.79         0.6160  SAMPLE
```

## Troubleshooting
- 400 error mentioning temperature or top_p -> Current OpenAI and Anthropic models no longer accept them: remove them and set effort
- RuntimeError: OPENAI_API_KEY is not set -> Fill .env or export the variable; never paste keys into code
- Ollama connection refused -> Start it with `ollama serve` (default port 11434)
- Your costs differ -> Prices change; update prices.yaml from the providers' pricing pages

## Try it yourself
- Add a fifth pattern to patterns.py that asks for the JSON and nothing else, with two examples instead of three. Run `python tokens_and_cost.py "<your pattern>"` for its tokens and monthly cost, then `compare.py` with your pattern. Rows without a key are skipped, because the sample answers cover only the four patterns of the video.
- Change tickets_per_month and output_tokens in tokens_and_cost.py.
- Run sampling_lab.py with top_p 0.9 and temperature 1.0.

## What this lab covers
Write prompts that give reliable, parseable answers, understand what sampling settings do, and choose a model on quality, speed and cost.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Local runs (no keys)
3. Compare providers
4. Exact token counts (optional)
5. Ollama (optional)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Adding real API keys to .env and installing Ollama with a 2.7 GB model: keys are never typed

See `CHANGES.md` for what was corrected compared with the first version of these files.
