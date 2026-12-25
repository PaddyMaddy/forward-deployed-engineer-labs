"""Load the PaddyMaddy knowledge base: Markdown files with a small front-matter header, split into chunks."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from langchain_core.documents import Document

FRONT = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.S)


def read_doc(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = FRONT.match(text)
    if not m:
        return {"id": path.stem, "title": path.stem, "access": "all"}, text
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    return meta, m.group(2)


def chunk_markdown(body: str) -> list[str]:
    """One chunk per line: each line of these policy pages is one self-contained rule. Headings are dropped.
    (Long documents need a real splitter, e.g. RecursiveCharacterTextSplitter with overlap.)"""
    return [line.strip() for line in body.splitlines() if line.strip() and not line.startswith("#")]


def load_kb(folder: str | Path) -> list[Document]:
    docs = []
    for path in sorted(Path(folder).glob("*.md")):
        meta, body = read_doc(path)
        for i, chunk in enumerate(chunk_markdown(body)):
            docs.append(Document(page_content=chunk, id=f"{meta['id']}#{i}", metadata={
                "doc_id": meta["id"], "title": meta.get("title", path.stem), "source": path.name, "chunk": i,
                "department": meta.get("department", ""), "access": meta.get("access", "all"),
                "updated": meta.get("updated", ""), "sha": hashlib.sha256(chunk.encode()).hexdigest()[:16]}))
    return docs
