"""Extract -> validate -> route.  python -m app.pipeline data/invoices"""
from __future__ import annotations

import sys
from pathlib import Path

from .extractors.docai import FixtureDocumentAI
from .extractors.pdf_text import PdfTextExtractor
from .models import Result
from .validate import validate

ROOT = Path(__file__).resolve().parents[1]


def process(path: str | Path, docai=None) -> Result:
    ex = PdfTextExtractor().extract(path)
    if ex is None:                                   # no text layer: a scan or a photo
        if docai is None:
            raise RuntimeError(f"{Path(path).name}: no text layer and no Document AI configured")
        ex = docai.extract(path)
    return validate(ex)


def main(folder: str) -> None:
    docai = FixtureDocumentAI(ROOT / "data" / "docai")
    print(f"{'file':<20} {'method':<12} {'decision':<8} {'min conf':>8}  issues")
    for p in sorted(Path(folder).glob("*.pdf")):
        r = process(p, docai)
        codes = ", ".join(f"{i.code}({i.field})" for i in r.issues) or "-"
        print(f"{p.name:<20} {r.extraction.method:<12} {r.decision:<8} {r.min_confidence:>8.2f}  {codes}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "invoices"))
