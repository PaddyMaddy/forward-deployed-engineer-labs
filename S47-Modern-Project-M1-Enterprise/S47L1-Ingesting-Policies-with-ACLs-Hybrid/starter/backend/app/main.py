"""Knowledge copilot API: starting point. Only /health exists; this lecture adds ingestion, retrieval and answers."""
from fastapi import FastAPI

app = FastAPI(title="PaddyMaddy Knowledge Copilot", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok"}
