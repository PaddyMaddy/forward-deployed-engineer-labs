"""Multimodal document assistant: ingest images (invoices, receipts, labels, screenshots) and recordings, extract what
can be trusted, queue the rest for a person, and answer questions with citations that point into the original file
(a bounding box in an image, a time range in a recording)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import pytesseract
from PIL import Image

import baseline_classifier
import ocr_pipeline
from audio_tools import segments
from embeddings import HashingEmbeddings
from stt import transcribe

EMB = HashingEmbeddings()
MIN_SCORE = 0.12


def row_box(row: dict) -> tuple[int, int, int, int]:
    """One box (left, top, width, height) around all cells of a table row."""
    boxes = [row[h][2] for h in ocr_pipeline.HEADER if row[h][2]]
    l, t = min(b[0] for b in boxes), min(b[1] for b in boxes)
    return l, t, max(b[0] + b[2] for b in boxes) - l, max(b[1] + b[3] for b in boxes) - t


@dataclass
class Chunk:
    doc_id: str
    modality: str
    locator: str
    text: str
    vector: list = field(repr=False, default_factory=list)


@dataclass
class DocAssistant:
    stt_engine: str = "sample"
    docs: dict = field(default_factory=dict)
    chunks: list = field(default_factory=list)
    review: list = field(default_factory=list)

    def ingest(self, path: str | Path) -> dict:
        path = Path(path)
        doc_id = path.name
        if path.suffix.lower() in (".wav", ".mp3", ".m4a"):
            info = {"doc_id": doc_id, "type": "recording", "segments": segments(path) if path.suffix == ".wav" else None}
            for s in transcribe(path, self.stt_engine):
                # plain-text engines give no end time: then cite only the start
                when = f"{s['start']:.1f} s" if s["end"] is None else f"{s['start']:.1f}-{s['end']:.1f} s"
                self._add(doc_id, "audio", when, f"{s['speaker']}: {s['text']}")
        else:
            c = baseline_classifier.classify(path)
            info = {"doc_id": doc_id, "type": c.doc_type, "confidence": c.confidence, "fields": c.key_fields}
            if c.doc_type == "invoice":
                ext = ocr_pipeline.extract(path)
                info["fields"] = {f["name"]: f["value"] for f in ext["fields"]}
                info["status"] = ext["status"]
                for r in ext["review"]:
                    self.review.append({"doc_id": doc_id, "field": r["name"], "value": r.get("value"), "reason": r["reason"]})
                for row in ext["table"]:
                    self._add(doc_id, "image", f"box {row_box(row)}",
                              f"Invoice line: {row['Description'][0]}, quantity {row['Qty'][0]}, unit price {row['Unit'][0]}, amount {row['Amount'][0]}")
            else:
                info["status"] = "auto-approved" if c.readable else "needs review"
                if not c.readable:
                    self.review.append({"doc_id": doc_id, "field": "document", "value": None, "reason": "low OCR confidence"})
            self._index_lines(doc_id, path)
        self.docs[doc_id] = info
        return info

    def _index_lines(self, doc_id: str, path: Path):
        d = pytesseract.image_to_data(Image.open(path), config="--psm 6", output_type=pytesseract.Output.DICT)
        lines: dict = {}
        for t, l, tp, w, h, b, p, ln in zip(d["text"], d["left"], d["top"], d["width"], d["height"], d["block_num"], d["par_num"], d["line_num"]):
            if t.strip():
                lines.setdefault((b, p, ln), []).append((t, l, tp, w, h))
        texts = []
        for ws in lines.values():
            l0, t0 = min(w[1] for w in ws), min(w[2] for w in ws)
            box = (l0, t0, max(w[1] + w[3] for w in ws) - l0, max(w[2] + w[4] for w in ws) - t0)
            texts.append(" ".join(w[0] for w in ws))
            self._add(doc_id, "image", f"box {box}", texts[-1])
        if len(texts) <= 12:                     # short documents (labels, receipts, dialogs) also get one whole-page chunk
            im = Image.open(path)
            self._add(doc_id, "image", f"whole page (0, 0, {im.width}, {im.height})", " / ".join(texts))

    def _add(self, doc_id, modality, locator, text):
        self.chunks.append(Chunk(doc_id, modality, locator, text, EMB.embed_query(text)))

    def ask(self, question: str, k: int = 2) -> dict:
        q = EMB.embed_query(question)
        hits = sorted(((c, sum(a * b for a, b in zip(q, c.vector))) for c in self.chunks), key=lambda x: -x[1])[:k]
        hits = [(c, s) for c, s in hits if s >= MIN_SCORE]
        if not hits:
            return {"answer": "I can't find that in the documents you gave me.", "citations": []}
        # offline answer: quote the evidence with numbered citations; a vision or text LLM would write a sentence from it
        answer = " ".join(f"{c.text} [{i}]" for i, (c, _) in enumerate(hits, 1))
        return {"answer": answer, "citations": [{"n": i, "doc_id": c.doc_id, "modality": c.modality, "locator": c.locator,
                                                  "score": round(s, 2)} for i, (c, s) in enumerate(hits, 1)]}
