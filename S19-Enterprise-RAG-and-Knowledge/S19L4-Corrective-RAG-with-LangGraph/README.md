# Corrective RAG with LangGraph and Graph RAG with Neo4j: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph, Neo4j (graph RAG) as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make RAG check its own retrieval (Corrective RAG in LangGraph) and answer multi-hop relationship questions with a knowledge graph.

## What's inside
| Folder / file | What it is |
|---|---|
| `crag.py` | Corrective RAG workflow (LangGraph) |
| `evaluator.py` | Retrieval evaluator (cross-encoder) |
| `web_search.py` | Offline or Tavily web search |
| `graph_rag.py` | Graph RAG agent with three graph tools |
| `graph_store.py` | Offline graph or Neo4j |
| `queries.cypher` | The Cypher queries |
| `load_neo4j.py` | Load the sample graph into Neo4j |
| `data/` | Policy pages, sample web pages and the org graph (sample data) |
| `test_crag_and_graph.py` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Query Rewriting, Multi-Query, Reranking and Compression"
- For the Neo4j part: Neo4j Desktop, Docker or a free AuraDB instance

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: start Neo4j (Docker image neo4j:2026.10, Neo4j Desktop or AuraDB Free) and copy .env.example to .env with your own values.

## Steps (same order as the video)
1. Draw the CRAG graph with `python crag.py --mermaid`.
2. Run `python crag.py` and follow the three routes.
3. Try the port question and the on-call question and see where vector RAG stops.
4. Run `python graph_rag.py`.
5. Optional: load the graph into Neo4j and run the same queries in Neo4j Browser.
6. Run `pytest -q`.

## Expected output
```
Q: How many days of annual leave do I get?
    retrieve: 6 chunks
    evaluate: best score 0.999 -> CORRECT
    refine: kept 1 of 6 chunks
    generate
A: Full-time employees get 24 days of paid annual leave per calendar year, credited monthly (2 days per month). [KB-HR-001#0] 

Q: When is the planned maintenance window of the finance portal?
    retrieve: 6 chunks
    evaluate: best score 0.114 -> AMBIGUOUS
    refine: kept 0 of 6 chunks
    rewrite for web: 'When planned maintenance window of finance portal'
    web search: 1 pages, 1 relevant
    generate
A: Planned maintenance of the finance portal happens on the first Sunday of each month from 2:00 to 4:00 a.m. Central Time. [https://www.paddymaddy.com/support/status] 

Q: What is the capital of Australia?
    retrieve: 6 chunks
    evaluate: best score 0.000 -> INCORRECT
    rewrite for web: 'capital of Australia'
    web search: 0 pages, 0 relevant
    generate
A: I don't know: nothing in the knowledge base or on the web answers this.

--- python graph_rag.py ---
A: Maddy is on call: KB-FIN-001 governs Finance Portal, which the Finance Apps team owns. 
A: If PaddyMaddy Connect VPN is down, these systems are affected: Finance Portal, HR Portal. 
A: Paddy owns KB-IT-001 (VPN and remote access), KB-IT-004 (Incident priorities and SLAs), KB-IT-009 (Laptop refresh), KB-SEC-002 (Passwords and MFA). 
```

## Troubleshooting
- `ServiceUnavailable: Couldn't connect to localhost:7687` -> Neo4j is not running or the Bolt port is different; check `docker ps` and NEO4J_URI
- Every question goes to the web -> The evaluator thresholds are too strict for your data; label 20 questions and tune UPPER / LOWER in evaluator.py
- You want the LLM to write Cypher -> Text-to-Cypher works for exploration, but in production prefer reviewed, parameterized queries exposed as tools (as here) and a read-only database user

## Try it yourself
- Add a question that needs two hops through DEPENDS_ON and check dependents_of finds it.
- Add a fourth graph tool: who_owns_system(system).
- Replace LocalWebSearch with TavilySearch using your own key.

## What this lab covers
Make RAG check its own retrieval (Corrective RAG in LangGraph) and answer multi-hop relationship questions with a knowledge graph.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Corrective RAG
3. Graph RAG (offline)
4. Graph RAG on Neo4j (optional)
5. Test

See `CHANGES.md` for what was corrected compared with the first version of these files.
