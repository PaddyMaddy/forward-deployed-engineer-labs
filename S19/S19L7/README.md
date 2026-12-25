# An Enterprise Knowledge Copilot with Citations: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match FastAPI, LangChain/LlamaIndex, LangGraph, Neo4j (graph RAG), pgvector, rerankers as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Put advanced RAG together into one copilot that a company could pilot, and prove its quality with an evaluation set instead of a demo question.

## What's inside
| Folder / file | What it is |
|---|---|
| `copilot.py` | The LangGraph workflow |
| `hybrid.py` | BM25 + reciprocal rank fusion |
| `api.py` | FastAPI service |
| `chat.py` | Terminal client |
| `eval_copilot.py` | Evaluation runner |
| `eval/questions.json` | Labeled questions (sample) |
| `store.py, indexer.py, relevance.py, answer.py` | Building blocks from the lecture "Citations, Abstention, Permission Filters and Incremental Indexing" |
| `graph_store.py, queries.cypher, load_neo4j.py` | Graph part from the lecture "Corrective RAG with LangGraph and Graph RAG with Neo4j" |
| `schema.sql` | pgvector schema |
| `data/` | Policy pages, users, org graph (sample data) |
| `test_copilot.py` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Query Rewriting, Multi-Query, Reranking and Compression", "Corrective RAG with LangGraph and Graph RAG with Neo4j", "Citations, Abstention, Permission Filters and Incremental Indexing"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run the evaluation without the window and find the failing question.
2. Read with_next() and run the evaluation again.
3. Ask questions with chat.py as different users.
4. Start the API and use /docs.
5. Run `pytest -q`.

## Expected output
```
PASS  paddy      How many days of annual leave do I get?                  -> KB-HR-001
PASS  paddy      VPN shows error 809 at the hotel, what do I do?          -> KB-IT-001
PASS  maddy      What is the meal limit per day when traveling abroad?    -> KB-FIN-001
PASS  paddy      How fast must a P1 incident be resolved?                 -> KB-IT-004, KB-IT-004
PASS  contractor How long is contractor remote access valid?              -> KB-IT-001
PASS  maddy      What documents does a new vendor submit?                 -> KB-PRC-003
PASS  maddy      What is the salary band for a senior engineer?           -> KB-HR-007
PASS  paddy      What is the salary band for a senior engineer?           -> ABSTAIN
PASS  contractor When is the general ledger locked at month end?          -> ABSTAIN
PASS  paddy      What is the office wifi password?                        -> ABSTAIN
PASS  paddy      Who is on call for the system where I submit expense cl  -> KB-FIN-001
PASS  paddy      Which systems are affected if the VPN is down?           -> PaddyMaddy Connect VPN

citation accuracy   9/9
answer contains fact 9/9
abstention accuracy 3/3
wrong abstentions   0
permission leaks    0
routing accuracy    2/2
```

## Troubleshooting
- A question passes 'citation accuracy' but the answer is still wrong -> That is why the evaluation also checks a fact in the answer; add expect_in_answer to every new question
- Permission leaks > 0 -> Stop and fix before anything else: check that BOTH the vector and the keyword search filter by group, and that graph entry nodes are found with the user's filter

## Try it yourself
- Add 10 questions from your own domain to eval/questions.json.
- Add a 'freshness' rule: warn when a cited page is older than 12 months.
- Replace the offline model with a real one (LLM_MODEL) and compare the metrics.

## What this lab covers
Put advanced RAG together into one copilot that a company could pilot, and prove its quality with an evaluation set instead of a demo question.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Evaluate
3. Use
4. Test
5. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Real model run needs a paid OpenAI key

See `CHANGES.md` for what was corrected compared with the first version of these files.
