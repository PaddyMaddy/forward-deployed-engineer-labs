# A Simple RAG Pipeline and Resume-to-Job Semantic Search: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Chroma, FAISS, Hugging Face, LangChain, LlamaIndex, Pinecone, PostgreSQL pgvector, spaCy, unstructured parsers as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build and evaluate a small RAG pipeline end to end, and a semantic search that explains its rankings.

## What's inside
| Folder / file | What it is |
|---|---|
| `docs/` | Knowledge-base article (sample) |
| `minirag/` | Package |
| `matcher/` | Package |
| `data/` | 10 evaluation questions with their source |
| `tests/` | Tests |
| `.env.example` | Key (placeholder only) |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Text Preprocessing, Features and NER with spaCy", "Loading and Chunking PDF, Word, Excel and Web Documents", "Vector Stores, BM25, Hybrid Search and a LlamaIndex RAG Pipeline"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `uv pip install -r requirements.txt`.
4. Download the spaCy model: `python -m spacy download en_core_web_sm`.
5. The first run downloads the embedding model all-MiniLM-L6-v2 (about 90 MB) to your Hugging Face cache; model files are never part of these exercise files.
6. Optional: copy `.env.example` to `.env` and add OPENAI_API_KEY for LLM answers.

## Steps (same order as the video)
1. Ask a few questions with `python -m minirag ask`.
2. Run `python -m minirag eval`.
3. Run `python -m matcher.match` and read the explanations.
4. Run the tests.

## Expected output
```
indexed 18 chunks from 13 documents
{"questions": 10, "hit@3": 1.0, "mrr": 0.95, "citation_ok": 1.0, "supported": 1.0}

Forward Deployed Engineer, Generative AI (PaddyMaddy, sample)
  candidate_01  score 0.777 (meaning 0.74, skills 83%)  matched ['aws', 'docker', 'evaluation', 'fastapi', 'langchain', 'llamaindex', 'llm', 'prompt engineering', 'python', 'rag']  missing ['azure', 'customer communication']
```

## Troubleshooting
- rag_db/ keeps old chunks after you edit docs -> Delete the rag_db folder and run again
- A skill is never found -> Add the spelling or plural to ALIASES in matcher/match.py

## Try it yourself
- Add five harder evaluation questions, including one the documents cannot answer.
- Handle 'AWS or Azure' as either-or in the matcher.
- Add a re-ranking step and compare MRR.

## What this lab covers
Build and evaluate a small RAG pipeline end to end, and a semantic search that explains its rankings.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. RAG
3. Matching
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
