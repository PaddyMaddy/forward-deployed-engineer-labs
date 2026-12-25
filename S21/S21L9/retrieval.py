"""Two separate indexes (policies, product sheets): each agent owns one. Local hashing embeddings, in memory."""
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore

from embeddings import HashingEmbeddings

HERE = Path(__file__).parent


def index(folder: str) -> InMemoryVectorStore:
    docs = []
    for p in sorted((HERE / "data" / folder).glob("*.md")):
        lines = [l.strip() for l in p.read_text().split("---")[-1].splitlines() if l.strip() and not l.startswith("#")]
        docs += [Document(page_content=l, id=f"{p.stem}#{i}", metadata={"source": p.name}) for i, l in enumerate(lines)]
    store = InMemoryVectorStore(HashingEmbeddings())
    store.add_documents(docs)
    return store


POLICIES, PRODUCTS = index("policies"), index("products")


def search(store, query: str, k: int = 3) -> str:
    return "\n".join(f"[{d.id}] {d.page_content}" for d in store.similarity_search(query, k=k))
