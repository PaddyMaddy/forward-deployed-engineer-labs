# Citations, Abstention, Permission Filters and Incremental Indexing: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match pgvector, FastAPI as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make a RAG service enterprise-ready: every answer cites its source, it says 'I don't know' instead of guessing, people only ever see documents they are allowed to read, and re-indexing is cheap.

## What's inside
| Folder / file | What it is |
|---|---|
| `app.py` | The FastAPI service |
| `store.py` | In-memory and pgvector stores with the permission filter |
| `indexer.py` | Incremental indexer |
| `answer.py` | Prompt, citation checker |
| `relevance.py` | Relevance gate |
| `schema.sql` | Database schema for pgvector |
| `ask_demo.py` | Six questions as three users |
| `data/` | Policy pages and sample users (sample data) |
| `test_knowledge_api.py` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Query Rewriting, Multi-Query, Reranking and Compression"
- FastAPI
- For the pgvector part: PostgreSQL with the vector extension (Docker image pgvector/pgvector or a managed service)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: PostgreSQL with pgvector (see COMMANDS.md); copy .env.example to .env.

## Steps (same order as the video)
1. Run `python ask_demo.py`.
2. Start the API and call /ask as different users.
3. Run the indexer, edit a policy, run it again.
4. Optional: switch to PostgreSQL + pgvector.
5. Run `pytest -q`.

## Expected output
```
lead-engineer@example.com asks: How many days of annual leave do I get?
    Full-time employees get 24 days of paid annual leave per calendar year, credited monthly (2 days per month). [1]
    [1] KB-HR-001 Leave policy (updated 2026-04-01, KB-HR-001#0, relevance 0.999)
engagement-lead@example.com asks: What is the salary band for a senior engineer?
    Band E2 (senior engineer): USD 125,000 to 165,000 per year. [1]
    [1] KB-HR-007 Salary bands 2026 (confidential) (updated 2026-07-01, KB-HR-007#1, relevance 0.992)
lead-engineer@example.com asks: What is the salary band for a senior engineer?
    I don't know based on the documents I can access.
contractor@example.com asks: When is the general ledger locked at month end?
    I don't know based on the documents I can access.
engagement-lead@example.com asks: When is the general ledger locked at month end?
    Day 3: the general ledger is locked at 6:00 p.m. Central Time; journal entries after the lock need controller approval. [1]
    [1] KB-FIN-010 Month-end close calendar (finance team only) (updated 2026-11-20, KB-FIN-010#1, relevance 0.999)
lead-engineer@example.com asks: What is the office wifi password?
    I don't know based on the documents I can access.

--- python indexer.py (first run, second run, after one edit, after deleting travel-policy.md) ---
added=40 changed=0 removed=0 unchanged=0  embedded=40
added=0 changed=0 removed=0 unchanged=40  embedded=0
added=0 changed=1 removed=0 unchanged=39  embedded=1
  changed: KB-FIN-001#1
added=0 changed=0 removed=4 unchanged=36  embedded=0
  removed: KB-FIN-002#0, KB-FIN-002#1, KB-FIN-002#2, KB-FIN-002#3
```

## Troubleshooting
- Filtering AFTER the vector search returns too few results -> Filter inside the query (WHERE access = ANY(...)); with pgvector 0.8 set hnsw.iterative_scan so the index keeps scanning until k rows pass
- Users get 'I don't know' too often -> Lower MIN_RELEVANCE a little or improve retrieval (see the lecture "Query Rewriting, Multi-Query, Reranking and Compression"); measure on labeled questions
- Identity from a header is easy to fake -> Here it keeps the exercise simple; in production read the user and groups from the SSO token (OIDC / Entra ID) in a FastAPI dependency

## Try it yourself
- Add a 'legal' group and a confidential page, and prove an IT user never sees it.
- Return 'last updated' warnings for sources older than 12 months.
- Add a /sources/{doc_id} endpoint so the UI can open the cited page.

## What this lab covers
Make a RAG service enterprise-ready: every answer cites its source, it says 'I don't know' instead of guessing, people only ever see documents they are allowed to read, and re-indexing is cheap.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run
3. Incremental indexing
4. PostgreSQL + pgvector (optional)
5. Test

See `CHANGES.md` for what was corrected compared with the first version of these files.
