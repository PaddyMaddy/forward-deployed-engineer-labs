# Vector Stores, BM25, Hybrid Search and a LlamaIndex RAG Pipeline: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

## 2. Run

```bash
python dense_stores.py
python hybrid.py
python llamaindex_rag.py
pytest -q
```

## 3. Optional managed stores

```bash
pip install pinecone "psycopg[binary]" pgvector
python pinecone_store.py
python pgvector_store.py
```
