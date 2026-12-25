# Ingesting Policies with ACLs, Hybrid Retrieval, Citations, Abstention: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match pgvector, FastAPI, Next.js as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build the retrieval core of an enterprise copilot: ACL-aware ingestion, hybrid search with RRF, cited answers and abstention, with every model behind an interface so it runs offline.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start: client documents, prompt, an API with only /health. Work here. |
| `final/backend/app/` | The finished backend (models, ingest, embeddings, store, retrieval, answer, API, CLI) |
| `final/backend/tests/` | 8 tests |
| `final/db/` | pgvector schema, hybrid SQL, Docker Compose for PostgreSQL 18 + pgvector |
| `final/data/policies/` | The client document kit (sample policies with ACL front matter) |
| `final/prompts/` | The answer system prompt |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- RAG and vector databases, FastAPI
- Python 3.13 with uv; Docker Desktop only for the optional pgvector part

## Setup
1. Open a terminal in `final/backend` (or in `starter/backend` to build it yourself).
2. Create a venv: `uv venv`, activate it, then `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Read the policies and their front matter.
2. Build models, ingestion and chunking.
3. Build the embedder, the store with the ACL pre-filter and BM25.
4. Fuse vector and keyword results with RRF; try the two CLI searches.
5. Add grounded answering with citation checks and abstention.
6. Try the ACL and tenant questions as Paddy, Maddy and the Northwind user.
7. Run the API and `pytest -q`.
8. Optional: start pgvector and read the SQL version.

## Expected output
```
$ python -m app.cli "What is the hotel limit per night in metro cities?" --show-hits
  POL-TRV-001#3  rrf=0.0328 sim=0.693 vec#1 kw#1
The hotel limit is USD 250 per night in metro cities and USD 175 per night in other cities. [1] Stays above the limit need approval from your manager before booking. [1]
  [1] POL-TRV-001 Travel Policy > Hotels
$ python -m app.cli "What are the compensation bands for L4 engineers?"
ABSTAINED (model_not_found): I can't find this in the documents you have access to.
$ pytest -q
........  [100%]
8 passed
```

## Troubleshooting
- `ModuleNotFoundError: app` -> Run the commands from the `backend` folder
- Every answer abstains -> Check POLICY_DIR points at data/policies and that each file starts with the --- front matter
- pgvector: `type "vector" does not exist` -> Run `CREATE EXTENSION vector;` (schema.sql does) in the same database

## Try it yourself
- Add a sixth policy for the finance group and ask about it as Paddy and as a finance user.
- Change rrf_k to 10 and watch how much one list dominates.
- Swap in OpenAIEmbedder and OpenAIChatLLM with your own key and compare the answers.

## What this lab covers
Build the retrieval core of an enterprise copilot: ACL-aware ingestion, hybrid search with RRF, cited answers and abstention, with every model behind an interface so it runs offline.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Try retrieval and answers
3. The mistake: one search without the filter
4. API and tests
5. Optional: pgvector (Docker)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Uvicorn + the /docs page in a browser
- POST /ask in the /docs page
- Docker compose up -d with pgvector
- Psql \dx

See `CHANGES.md` for what was corrected compared with the first version of these files.
