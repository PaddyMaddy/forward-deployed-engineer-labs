# Citations, Abstention, Permission Filters and Incremental Indexing: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt "tokenizers<0.22"
```

## 2. Run

```bash
python ask_demo.py
uvicorn app:app --port 8000
curl.exe --% -s localhost:8000/ask -H "X-User: maddy@paddymaddy.com" -H "content-type: application/json" -d "{\"question\": \"What is the salary band for a senior engineer?\"}"
curl.exe --% -s localhost:8000/ask -H "X-User: paddy@paddymaddy.com" -H "content-type: application/json" -d "{\"question\": \"What is the salary band for a senior engineer?\"}"
```

## 3. Incremental indexing

```bash
python indexer.py
python indexer.py
(edit data/kb/expense-policy.md)
python indexer.py
```

## 4. PostgreSQL + pgvector (optional)

```bash
docker run -d --name pg -e POSTGRES_PASSWORD=$env:PGPASSWORD -p 5432:5432 pgvector/pgvector:pg18
$env:DATABASE_URL="postgresql://postgres@localhost:5432/postgres" (with $env:PGPASSWORD set)
psql $env:DATABASE_URL -f schema.sql
uvicorn app:app --port 8000
```

## 5. Test

```bash
pytest -q
```
