# Conversation Memory, Debugging and First Output Evaluation: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python, provider SDKs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Choose a conversation memory on purpose, debug LLM behavior from traces, and measure output quality with a small evaluation set before changing prompts.

## What's inside
| Folder / file | What it is |
|---|---|
| `memory.py` | Four memory strategies with token counts |
| `tracing.py` | JSON Lines tracer with key redaction |
| `chat_demo.py` | The forgetting bug, found from traces |
| `evalset.jsonl` | 10 evaluation tickets |
| `sut.py` | The prompt under test |
| `evaluate.py` | First evaluation: metrics and failures |
| `judge.py` | LLM-as-judge rubric and agreement check |
| `local_model.py` | Local model (from the lecture "Prompt Patterns, Sampling Settings, Model Choice and Token Cost") |
| `samples/` | Sample answers of a hosted model |
| `test_memory_eval.py` | Tests |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Structured Outputs, Streaming, Parsing Errors and Guardrails"
- Optional: a key for the hosted model and the judge

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `uv pip install -r requirements.txt` (the local evaluation downloads SmolLM2-135M, about 270 MB, once).

## Steps (same order as the video)
1. Run `python chat_demo.py` and explain from the trace why two strategies forget.
2. Run both evaluations and compare the summaries.
3. Read the FAIL lines and decide what to change first.
4. Run `pytest -q`.

## Expected output
```
full     last call: 10 messages, 127 tokens -> We are talking about INC0010002 and you are Maddy.
window   last call: 5 messages,  66 tokens -> I don't have the ticket number and I don't know your name.
budget   last call: 5 messages,  66 tokens -> I don't have the ticket number and I don't know your name.
summary  last call: 6 messages, 109 tokens -> We are talking about INC0010002 and you are Maddy.

python evaluate.py --model local
{"items": 10, "valid_json": 0.1, "queue_accuracy": 0.0, "keyword_coverage": 0.1, "pii_leaks": 0}
python evaluate.py --model sample
{"items": 10, "valid_json": 1.0, "queue_accuracy": 1.0, "keyword_coverage": 0.9, "pii_leaks": 0}
```

## Troubleshooting
- Traces grow without limit -> Rotate the .jsonl files daily and never store raw personal data in them
- Judge scores look random -> Check agreement with your own scores on 10-20 items first; fix the rubric before trusting it

## Try it yourself
- Add five tickets to evalset.jsonl, including one with a phone number.
- Swap extractive_summary for an LLM summary and compare tokens.
- Add latency percentiles to evaluate.py.

## What this lab covers
Choose a conversation memory on purpose, debug LLM behavior from traces, and measure output quality with a small evaluation set before changing prompts.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Memory and traces
3. Evaluation
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
