# Corrective RAG with LangGraph and Graph RAG with Neo4j: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt "tokenizers<0.22"
```

## 2. Corrective RAG

```bash
python crag.py --mermaid
python crag.py
python crag.py "Which TCP port number does PaddyMaddy Connect use?"
python crag.py "Who is on call for the system where I submit expense claims?"
```

## 3. Graph RAG (offline)

```bash
python graph_rag.py
python load_neo4j.py --dry-run
```

## 4. Graph RAG on Neo4j (optional)

```bash
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH="neo4j/$env:NEO4J_PASSWORD" neo4j:2026.10
$env:NEO4J_URI="neo4j://localhost:7687"; $env:NEO4J_USER="neo4j"; $env:NEO4J_PASSWORD="<your password>"
python load_neo4j.py
python graph_rag.py
```

## 5. Test

```bash
pytest -q
```
