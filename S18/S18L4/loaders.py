"""Loaders: every source becomes a list of LangChain Documents (text + metadata). Good metadata (source, page,
section, sheet, row, url) is what lets a RAG answer cite where it found something."""
from __future__ import annotations

from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from docx import Document as DocxDocument
from langchain_core.documents import Document
from openpyxl import load_workbook
from pypdf import PdfReader


def load_pdf(path: Path) -> list[Document]:
    reader = PdfReader(path)
    return [Document(page_content=p.extract_text() or "", metadata={"source": path.name, "page": i, "type": "pdf"})
            for i, p in enumerate(reader.pages, 1)]


def load_docx(path: Path) -> list[Document]:
    """Word -> Markdown (headings become #, tables become rows), so the splitter can keep sections together."""
    d = DocxDocument(path)
    lines = []
    body = d.element.body
    paras = {p._p: p for p in d.paragraphs}
    tables = {t._tbl: t for t in d.tables}
    for child in body.iterchildren():
        if child in paras:
            p = paras[child]
            style = p.style.name
            if style == "Title":
                lines.append(f"# {p.text}")
            elif style.startswith("Heading"):
                lines.append("#" * (int(style.split()[-1]) + 1) + f" {p.text}")
            elif style.startswith("List"):
                lines.append(f"- {p.text}")
            elif p.text.strip():
                lines.append(p.text)
        elif child in tables:
            rows = [[c.text for c in r.cells] for r in tables[child].rows]
            lines.append("| " + " | ".join(rows[0]) + " |")
            lines.append("|" + "---|" * len(rows[0]))
            lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return [Document(page_content="\n".join(lines), metadata={"source": path.name, "type": "docx", "author": d.core_properties.author})]


def load_xlsx(path: Path) -> list[Document]:
    """Spreadsheets: one Document per row ("column: value; ..."), never one blob of cells."""
    wb = load_workbook(path, read_only=True, data_only=True)
    docs = []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        header = [str(h) for h in rows[0]]
        for n, r in enumerate(rows[1:], 2):
            text = "; ".join(f"{h}: {v.isoformat() if hasattr(v, 'isoformat') else v}" for h, v in zip(header, r) if v is not None)
            docs.append(Document(page_content=text, metadata={"source": path.name, "sheet": ws.title, "row": n, "type": "xlsx"}))
    return docs


def load_web(url: str, transport: httpx.BaseTransport | None = None) -> list[Document]:
    """Fetch a page and keep only the main content (no menus, footers, scripts)."""
    with httpx.Client(timeout=10, transport=transport, headers={"User-Agent": "paddymaddy-rag-loader/1.0"}) as c:
        r = c.get(url)
        r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()
    main = soup.find("main") or soup.body
    text = "\n".join(line.strip() for line in main.get_text("\n").splitlines() if line.strip())
    return [Document(page_content=text, metadata={"source": url, "title": soup.title.string if soup.title else "", "type": "web"})]
