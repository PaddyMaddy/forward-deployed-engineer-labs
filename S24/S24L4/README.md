# RAGAS Metrics and Agent Task-Success and Tool-Choice Evals: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match RAGAS, LangSmith/Langfuse evals as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Measure a RAG pipeline (retrieval and answers) and an agent (task success, tool choice, step policy) with exact metrics, RAGAS, and the LangSmith / Langfuse experiment workflows.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/, kb/` | App under test and knowledge base |
| `data/` | RAG eval set and recorded agent runs |
| `evals/` | Retrieval, RAGAS, agent evals and platform uploads |
| `tests/` | Tests |
| `requirements.txt, .env.example` | Packages and settings |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Golden Datasets, Rubric Evals and a Calibrated LLM-as-Judge"
- RAG and agents
- Optional: OpenAI key (or local Ollama), LangSmith and Langfuse accounts

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run the retrieval metrics.
2. Run the RAGAS metrics (non-LLM; add --llm if you have a model).
3. Run the agent evals and read A03, A04, A05.
4. Optional: upload to LangSmith and Langfuse and compare the UIs.

## Expected output
```
{
 "k": 3,
 "precision@k": 0.367,
 "recall@k": 1.0,
 "hit_rate": 1.0,
 "mrr": 1.0,
 "misses": []
}
id                 rougeL   string_similarity
...
mean                0.478               0.405
...
task success 4/5 | mean tool selection 0.83 | policy order violations ['A04'] | mean RAGAS tool-call accuracy 0.367
```

## Troubleshooting
- ImportError: rapidfuzz is required -> `uv pip install rapidfuzz` (NonLLMStringSimilarity needs it)
- RAGAS LLM metrics fail with a structured-output error -> Use a model that supports JSON/tool output; for Ollama set OPENAI_BASE_URL and a capable model

## Try it yourself
- Add a question that needs three articles and watch recall@3.
- Change REQUIRED_ORDER to also require lookup_user first.
- Run with --version v1 and compare ROUGE-L.

## What this lab covers
Measure a RAG pipeline (retrieval and answers) and an agent (task success, tool choice, step policy) with exact metrics, RAGAS, and the LangSmith / Langfuse experiment workflows.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. RAG and agent evals
3. With an LLM and the platforms (optional)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, the --llm run needs a paid provider key
- SIM, LangSmith and Langfuse need signed-in accounts and API keys

See `CHANGES.md` for what was corrected compared with the first version of these files.
