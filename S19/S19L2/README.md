# Query Rewriting, Multi-Query, Reranking and Compression: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Make retrieval robust to the way people really ask: rewrite queries, search with several phrasings and fuse the results, rerank with a cross-encoder and compress the context before it reaches the model.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of the demo: baseline only, TODOs for the four techniques. Work here. |
| `final/` | The finished code, the comparison script and the tests |
| `final/data/kb/` | 10 PaddyMaddy policy pages (sample data) |
| `final/prompts/` | The rewrite and multi-query prompts |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Basic RAG: chunks, embeddings, vector search
- Python virtual environment from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. The first run downloads the 4 MB FlashRank model to your temp folder (set FLASHRANK_CACHE to choose another folder).

## Steps (same order as the video)
1. Run the baseline for the food-allowance question and see it miss.
2. Implement query rewriting.
3. Implement multi-query and reciprocal rank fusion.
4. Implement the cross-encoder reranker and contextual compression.
5. Run `python compare.py --show ...` and `python compare.py`.
6. Run `pytest -q`.

## Expected output
```
question                                            base  b+rr  rewr multi  m+rr
How do I work from home securely?                      3     1     1     1     1
Remote access keeps timing out at the hotel            1     1     1     1     1
What's the daily food allowance on a business tri      -     -     1     1     1
Who must sign off a 2,500 dollar claim?                1     1     1     1     1
How many vacation days do I get?                       1     1     1     1     1
My computer is old, can I get a new one?               -     1     1     1     1
How fast must IT react when the payment system is      1     1     1     1     1
How often should I change my password?                 1     1     1     1     1
What paperwork does a new supplier need?               -     1     1     3     1
Can I fly business class to Singapore?                 -     1     1     1     1
(1 = right policy ranked first, 3 = in the top 3, - = missed)
baseline              hit@1 5/10   hit@3 6/10
baseline k=10+rerank  hit@1 9/10   hit@3 9/10
rewrite               hit@1 10/10   hit@3 10/10
multi-query+RRF       hit@1 9/10   hit@3 10/10
multi+RRF+rerank      hit@1 10/10   hit@3 10/10
```

## Troubleshooting
- FlashRank download fails behind a proxy -> Download once on a network that allows huggingface.co, or set FLASHRANK_CACHE to a folder that already holds the model
- `ImportError: cannot import name 'MultiQueryRetriever' from 'langchain.retrievers'` -> LangChain 1.x moved the legacy retrievers to `langchain-classic`; this lesson builds multi-query in a few lines of LCEL instead
- With a real LLM the rewrite column drops below 10/10 -> Expected: the offline table was written for these questions. Keep the reranker; tune prompts/rewrite.txt with examples of your company's vocabulary

## Try it yourself
- Add five questions of your own and see which strategy fails first.
- Change per_query and the RRF constant k and watch hit@1.
- Swap HashingEmbeddings for a real embedding model and compare the baseline column.

## What this lab covers
Make retrieval robust to the way people really ask: rewrite queries, search with several phrasings and fuse the results, rerank with a cross-encoder and compress the context before it reaches the model.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run (in final/ or in starter/ after you finish the TODOs)
3. Optional: a real model instead of the offline stand-in

See `CHANGES.md` for what was corrected compared with the first version of these files.
