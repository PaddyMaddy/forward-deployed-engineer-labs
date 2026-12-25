"""Web search for the corrective step. LocalWebSearch reads sample public pages from data/web_snippets.json so the
exercise runs offline; TavilySearch calls the Tavily Search API (needs TAVILY_API_KEY, paid after the free credits)."""
import json
import os
from pathlib import Path

from embeddings import tokens

HERE = Path(__file__).parent


class LocalWebSearch:
    def __init__(self, path: Path = HERE / "data" / "web_snippets.json"):
        self.pages = json.loads(path.read_text(encoding="utf-8"))

    def search(self, query: str, max_results: int = 2) -> list[dict]:
        q = set(tokens(query))
        ranked = sorted(self.pages, key=lambda p: len(q & set(tokens(p["title"] + " " + p["content"]))), reverse=True)
        return [p for p in ranked[:max_results] if q & set(tokens(p["title"] + " " + p["content"]))]


class TavilySearch:
    """POST https://api.tavily.com/search with a bearer key; returns results with url, title and content."""

    def search(self, query: str, max_results: int = 3) -> list[dict]:
        import httpx
        r = httpx.post("https://api.tavily.com/search", timeout=30,
                       headers={"Authorization": f"Bearer {os.environ['TAVILY_API_KEY']}"},
                       json={"query": query, "max_results": max_results, "search_depth": "basic"})
        r.raise_for_status()
        return [{"url": x["url"], "title": x["title"], "content": x["content"]} for x in r.json()["results"]]


def get_search():
    return TavilySearch() if os.getenv("TAVILY_API_KEY") else LocalWebSearch()
