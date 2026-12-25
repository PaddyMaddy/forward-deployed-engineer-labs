"""One search over three kinds of content: text policies, images (their OCR text) and audio (transcript segments).
Every hit keeps a pointer back to the original: a line in a page, a bounding box in an image, a time in a recording."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

from embeddings import HashingEmbeddings
from stt import transcribe

HERE = Path(__file__).parent
EMB = HashingEmbeddings()


@dataclass
class Item:
    modality: str            # text | image | audio
    source: str
    locator: str             # "line 3" | "box (x, y, w, h)" | "00:04.4-00:08.0"
    text: str
    vector: list


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def time_range(start: float, end: float | None) -> str:
    """Plain-text engines give no end time: then show only the start."""
    return mmss(start) if end is None else f"{mmss(start)}-{mmss(end)}"


def build(stt_engine: str = "sample") -> list[Item]:
    items = []
    for p in sorted((HERE / "data" / "kb").glob("*.md")):
        body = p.read_text().split("---")[-1]
        for i, line in enumerate(l.strip() for l in body.splitlines() if l.strip() and not l.startswith("#")):
            items.append(Item("text", p.name, f"line {i + 1}", line, []))
    import pytesseract
    from PIL import Image
    for p in sorted((HERE / "data" / "images").glob("*.png")):
        d = pytesseract.image_to_data(Image.open(p), config="--psm 6", output_type=pytesseract.Output.DICT)
        lines: dict = {}
        for t, l, tp, w, h, b, par, ln in zip(d["text"], d["left"], d["top"], d["width"], d["height"], d["block_num"], d["par_num"], d["line_num"]):
            if t.strip():
                lines.setdefault((b, par, ln), []).append((t, l, tp, w, h))
        for ws in lines.values():
            l0, t0 = min(w[1] for w in ws), min(w[2] for w in ws)
            r0, b0 = max(w[1] + w[3] for w in ws), max(w[2] + w[4] for w in ws)
            items.append(Item("image", p.name, f"box ({l0}, {t0}, {r0 - l0}, {b0 - t0})", " ".join(w[0] for w in ws), []))
    for p in sorted((HERE / "data" / "audio").glob("*.wav")):
        for s in transcribe(p, stt_engine):
            items.append(Item("audio", p.name, time_range(s['start'], s['end']), f"{s['speaker']}: {s['text']}", []))
    for it, v in zip(items, EMB.embed_documents([it.text for it in items])):
        it.vector = v
    return items


def search(items: list[Item], query: str, k: int = 3, modality: str | None = None) -> list[tuple[Item, float]]:
    q = EMB.embed_query(query)
    scored = [(it, sum(a * b for a, b in zip(q, it.vector))) for it in items if modality in (None, it.modality)]
    return sorted(scored, key=lambda x: -x[1])[:k]
