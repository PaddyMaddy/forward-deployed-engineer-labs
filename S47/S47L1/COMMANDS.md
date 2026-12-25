# Ingesting Policies with ACLs, Hybrid Retrieval, Citations, Abstention: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
cd final/backend
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Try retrieval and answers

```bash
python -m app.cli "What is the hotel limit per night in metro cities?" --show-hits
python -m app.cli "POL-SEC-003" --show-hits
python -m app.cli "What are the compensation bands for L4 engineers?"
python -m app.cli "What are the compensation bands for L4 engineers?" --user maddy --groups all-staff,hr
python -m app.cli "What is the hotel limit per night?" --user nw.user --tenant northwind-sample
python -m app.cli "What is the parental leave policy for employees on Mars?"
```

## 3. The mistake: one search without the filter

In `app/store.py`, change the first line of `keyword_search` from `docs = self.visible(p, doc_filter)` to `docs = list(self.chunks.values())`, run the Northwind question again, then put the line back.

```bash
python -m app.cli "What is the hotel limit per night?" --user nw.user --tenant northwind-sample
```

## 4. API and tests

```bash
uvicorn app.main:app --port 8000
pytest -q
```

## 5. Optional: pgvector (Docker)

```bash
docker compose -f ../db/docker-compose.yml up -d
psql postgresql://copilot@localhost:5432/copilot -c "\dx"
```
