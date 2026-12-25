"""Load policy documents (Markdown with a front-matter ACL block) and split them into heading-based chunks."""
from __future__ import annotations

import re
from pathlib import Path

from .models import Chunk

MAX_CHARS = 700


def parse_front_matter(raw: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise ValueError("missing front matter (--- ... ---) with tenant and groups")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    for key in ("doc_id", "title", "tenant", "groups"):
        if not meta.get(key):
            raise ValueError(f"front matter needs '{key}'")
    return meta, m.group(2)


def split_sections(body: str) -> list[tuple[str, str]]:
    """One chunk per '## ' section; long sections are split on paragraphs."""
    out, heading, buf = [], "Overview", []
    for line in body.splitlines():
        if line.startswith("## "):
            if "".join(buf).strip():
                out.append((heading, "\n".join(buf).strip()))
            heading, buf = line[3:].strip(), []
        elif not line.startswith("# "):
            buf.append(line)
    if "".join(buf).strip():
        out.append((heading, "\n".join(buf).strip()))
    final = []
    for h, text in out:
        while len(text) > MAX_CHARS:
            cut = text.rfind("\n", 0, MAX_CHARS)
            cut = cut if cut > 0 else MAX_CHARS
            final.append((h, text[:cut].strip()))
            text = text[cut:].strip()
        final.append((h, text))
    return final


def load_document(path: Path) -> list[Chunk]:
    meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
    groups = [g.strip() for g in meta["groups"].split(",") if g.strip()]
    return [Chunk(id=f"{meta['doc_id']}#{i}", doc_id=meta["doc_id"], title=meta["title"], heading=h, text=t,
                  tenant=meta["tenant"], groups=groups, classification=meta.get("classification", "internal"),
                  updated=meta.get("updated", ""))
            for i, (h, t) in enumerate(split_sections(body), 1)]


def load_folder(folder: str | Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for p in sorted(Path(folder).glob("*.md")):
        chunks += load_document(p)
    return chunks
