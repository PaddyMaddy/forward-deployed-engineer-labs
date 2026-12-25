"""Chunking strategies side by side: fixed-size recursive splitting, Markdown-header aware splitting, row records for
spreadsheets, and LlamaIndex's token-based SentenceSplitter. Writes outputs/chunks.jsonl."""
from __future__ import annotations

import http.server
import json
import threading
from functools import partial
from pathlib import Path

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from loaders import load_docx, load_pdf, load_web, load_xlsx

HERE = Path(__file__).parent
DATA = HERE / "data"


def recursive(docs, size: int = 400, overlap: int = 60):
    return RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap, separators=["\n\n", "\n", ". ", " ", ""]).split_documents(docs)


def by_headers(docs):
    md = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "title"), ("##", "section"), ("###", "subsection")], strip_headers=False)
    out = []
    for d in docs:
        for c in md.split_text(d.page_content):
            c.metadata = d.metadata | c.metadata
            out.append(c)
    return recursive(out, 400, 40)


def llamaindex_nodes(docs, chunk_size: int = 96, overlap: int = 16):
    from llama_index.core import Document as LIDocument
    from llama_index.core.node_parser import SentenceSplitter
    li = [LIDocument(text=d.page_content, metadata=d.metadata) for d in docs]
    return SentenceSplitter(chunk_size=chunk_size, chunk_overlap=overlap).get_nodes_from_documents(li)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):          # keep the demo output clean
        pass


def serve(folder: Path, port: int):
    """A throw-away local web server, so the web loader is shown on a real HTTP request."""
    handler = partial(QuietHandler, directory=str(folder))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main(port: int = 9431) -> dict:
    srv = serve(DATA, port)
    try:
        web = load_web(f"http://127.0.0.1:{port}/status_page.html")
    finally:
        srv.shutdown()
    pdf, docx, xlsx = load_pdf(DATA / "it_policy.pdf"), load_docx(DATA / "onboarding_guide.docx"), load_xlsx(DATA / "asset_register.xlsx")
    plan = {"pdf (recursive 400/60)": recursive(pdf), "docx (headers + recursive)": by_headers(docx),
            "xlsx (one record per row)": xlsx, "web (main content, recursive)": recursive(web)}
    print(f"{'source / strategy':<32} {'docs':>4} {'chunks':>6} {'avg chars':>9}")
    raw = {"pdf (recursive 400/60)": pdf, "docx (headers + recursive)": docx, "xlsx (one record per row)": xlsx, "web (main content, recursive)": web}
    for k, chunks in plan.items():
        print(f"{k:<32} {len(raw[k]):>4} {len(chunks):>6} {sum(len(c.page_content) for c in chunks) / len(chunks):>9.0f}")
    nodes = llamaindex_nodes(pdf)
    print(f"{'pdf (LlamaIndex 96 tokens/16)':<32} {len(pdf):>4} {len(nodes):>6} {sum(len(n.text) for n in nodes) / len(nodes):>9.0f}")
    sample = plan["docx (headers + recursive)"][3]
    print(f"\nexample chunk with metadata:\n  {sample.metadata}\n  {sample.page_content[:160]!r}")
    print(f"web page after cleaning starts with: {web[0].page_content[:60]!r} (title: {web[0].metadata['title']!r})")
    (HERE / "outputs").mkdir(exist_ok=True)
    with (HERE / "outputs" / "chunks.jsonl").open("w", encoding="utf-8") as fh:
        for chunks in plan.values():
            for c in chunks:
                fh.write(json.dumps({"text": c.page_content, "metadata": {k: str(v) for k, v in c.metadata.items()}}) + "\n")
    print("wrote outputs/chunks.jsonl")
    return plan


if __name__ == "__main__":
    main()
