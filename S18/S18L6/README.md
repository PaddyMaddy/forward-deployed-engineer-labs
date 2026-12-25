# Vector Stores, BM25, Hybrid Search and a LlamaIndex RAG Pipeline: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match FAISS, Chroma, Pinecone, PostgreSQL pgvector, LlamaIndex as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Index the same knowledge base in several vector stores, compare keyword, dense and hybrid retrieval with real metrics, and answer with citations.

## What's inside
| Folder / file | What it is |
|---|---|
| `kb/` | Sample knowledge-base article |
| `queries.jsonl` | 12 labeled queries |
| `common.py` | Embeddings and metrics |
| `dense_stores.py` | FAISS and Chroma |
| `hybrid.py` | BM25, dense and RRF hybrid, evaluated |
| `llamaindex_rag.py` | LlamaIndex retrieval + cited answer |
| `pinecone_store.py` | Pinecone serverless (needs an account) |
| `pgvector_store.py` | PostgreSQL + pgvector (needs a database) |
| `test_retrieval.py` | Tests |
| `.env.example` | Keys (placeholders only) |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Loading and Chunking PDF, Word, Excel and Web Documents", "Retrieval Foundations: Embeddings, Vector Stores, Hybrid Search, RAG" (retrieval theory)
- Optional: a Pinecone account; PostgreSQL with pgvector

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `uv pip install -r requirements.txt`.
4. The first run downloads the embedding model all-MiniLM-L6-v2 (about 90 MB) to your Hugging Face cache; model files are never part of these exercise files.

## Steps (same order as the video)
1. Run dense_stores.py.
2. Run hybrid.py and read where the methods disagree.
3. Run llamaindex_rag.py.
4. Optional: Pinecone and pgvector.
5. Run the tests.

## Expected output
```
method          hit@1  hit@3    MRR
BM25             0.92   0.92  0.926
dense            0.92   1.00  0.958
hybrid (RRF)     0.92   1.00  0.944

where they disagree (rank of the right article):
  'how do I get into the finance share'         BM25 #9  dense #1  hybrid #3
  'rejoin PaddyMaddy-Staff'                     BM25 #1  dense #2  hybrid #1
```

## Troubleshooting
- Chroma: collection name error -> Names need 3-512 characters from letters, digits, '.', '_' and '-'
- LlamaIndex tries to call OpenAI -> Set Settings.llm (here MockLLM) and Settings.embed_model before building the index
- Scores differ slightly -> Other library versions change the last digits; the ranking should stay

## Try it yourself
- Add 5 harder queries and re-run hybrid.py.
- Change the RRF constant k from 60 to 10.
- Add a cross-encoder re-ranker on the top 10 and measure MRR again.

## What this lab covers
Index the same knowledge base in several vector stores, compare keyword, dense and hybrid retrieval with real metrics, and answer with citations.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run
3. Optional managed stores

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Needs a paid API key / account we do not have

See `CHANGES.md` for what was corrected compared with the first version of these files.
