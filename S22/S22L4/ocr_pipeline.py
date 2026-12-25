"""OCR pipeline for invoices: words with bounding boxes and confidence (Tesseract) -> lines -> header fields and a
line-item table rebuilt from column positions -> arithmetic checks -> fields that fail go to a human review queue.
python ocr_pipeline.py data/images/invoice_pm-inv-2041.png"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import pytesseract
from PIL import Image

MIN_CONF = 0.80          # below this a field is reviewed by a person
TAX_RATE = 0.0825        # sample sales tax rate on the sample invoice (Austin, TX combined rate)
HEADER = ["Description", "Qty", "Unit", "Amount"]


@dataclass
class Word:
    text: str
    conf: float
    box: tuple[int, int, int, int]          # left, top, width, height in image pixels
    line: tuple[int, int, int]               # block, paragraph, line


@dataclass
class Field:
    name: str
    value: str | None
    conf: float
    box: tuple[int, int, int, int] | None
    issue: str = ""


def words(path) -> tuple[list[Word], tuple[int, int]]:
    im = Image.open(path)
    d = pytesseract.image_to_data(im, config="--psm 6", output_type=pytesseract.Output.DICT)
    out = [Word(t, float(c) / 100, (l, tp, w, h), (b, p, ln)) for t, c, l, tp, w, h, b, p, ln in
           zip(d["text"], d["conf"], d["left"], d["top"], d["width"], d["height"], d["block_num"], d["par_num"], d["line_num"])
           if t.strip() and float(c) >= 0]
    return out, im.size


def lines(ws: list[Word]) -> list[list[Word]]:
    groups: dict[tuple, list[Word]] = {}
    for w in ws:
        groups.setdefault(w.line, []).append(w)
    return sorted((sorted(g, key=lambda w: w.box[0]) for g in groups.values()), key=lambda g: g[0].box[1])


def union(ws: list[Word]) -> tuple[int, int, int, int]:
    l, t = min(w.box[0] for w in ws), min(w.box[1] for w in ws)
    r, b = max(w.box[0] + w.box[2] for w in ws), max(w.box[1] + w.box[3] for w in ws)
    return l, t, r - l, b - t


def num(s: str) -> float | None:
    s = s.replace(",", "")
    return float(s) if re.fullmatch(r"\d+(\.\d+)?", s) else None


def find(ls, pattern: str, name: str) -> Field:
    for ln in ls:
        text = " ".join(w.text for w in ln)
        m = re.search(pattern, text)
        if m:
            hit = [w for w in ln if w.text in m.group(1) or m.group(1).startswith(w.text)] or ln
            return Field(name, m.group(1), round(min(w.conf for w in hit), 2), union(hit))
    return Field(name, None, 0.0, None, "not found")


def table(ls) -> list[dict]:
    head_i = next((i for i, ln in enumerate(ls) if [w.text for w in ln][:2] == HEADER[:2]), None)
    if head_i is None:
        return []
    head = ls[head_i]
    starts = [next((w.box[0] for w in head if w.text.startswith(h)), None) for h in HEADER]
    if None in starts:          # a header word was misread: no table, the arithmetic check sends the invoice to review
        return []
    rows = []
    for ln in ls[head_i + 1:]:
        if ln[0].text.lower().startswith("subtotal"):
            break
        cells = {h: [] for h in HEADER}
        for w in ln:
            col = max(i for i, x in enumerate(starts) if w.box[0] >= x - 25) if w.box[0] >= starts[0] - 25 else 0
            cells[HEADER[col]].append(w)
        rows.append({h: (" ".join(w.text for w in ws), round(min((w.conf for w in ws), default=0), 2), union(ws) if ws else None)
                     for h, ws in cells.items()})
    return rows


def extract(path) -> dict:
    ws, size = words(path)
    ls = lines(ws)
    fields = [find(ls, r"(PM-INV-\d+)", "invoice_number"), find(ls, r"Date:\s*(\S+)", "invoice_date"),
              find(ls, r"(PO-\d{4}-\d{4})", "po_number"), find(ls, r"Subtotal\s+([\d,.]+)", "subtotal"),
              find(ls, r"Sales tax 8.25%\s+([\d,.]+)", "tax"), find(ls, r"Total USD\s+([\d,.]+)", "total")]
    rows = table(ls)
    f = {x.name: x for x in fields}
    # checks a person would do: every line adds up, the lines make the subtotal, tax and total are consistent
    line_sum = 0.0
    for r in rows:
        q, u, a = num(r["Qty"][0]), num(r["Unit"][0]), num(r["Amount"][0])
        r["check"] = "ok" if None not in (q, u, a) and abs(q * u - a) < 0.01 else "qty x unit != amount"
        line_sum += a or 0
    sub, tax, total = (num(f[k].value or "") for k in ("subtotal", "tax", "total"))
    if sub is None or abs(line_sum - sub) > 0.01:
        f["subtotal"].issue = f"lines add up to {line_sum:,.2f}"
    if None in (sub, tax) or abs(sub * TAX_RATE - tax) > 0.01:
        f["tax"].issue = "tax is not 8.25% of the subtotal"
    if None in (sub, tax, total) or abs(sub + tax - total) > 0.01:
        f["total"].issue = "subtotal + tax != total"
    review = [asdict(x) | {"reason": x.issue or f"low OCR confidence {x.conf:.2f}"} for x in fields if x.issue or x.conf < MIN_CONF]
    review += [{"name": f"line {i + 1}", "value": r["Description"][0], "reason": r["check"]} for i, r in enumerate(rows) if r["check"] != "ok"]
    return {"file": Path(path).name, "size": size, "words": len(ws), "mean_conf": round(sum(w.conf for w in ws) / len(ws), 2),
            "fields": [asdict(x) for x in fields], "table": rows, "review": review,
            "status": "needs review" if review else "auto-approved"}


if __name__ == "__main__":
    res = extract(sys.argv[1] if len(sys.argv) > 1 else "data/images/invoice_pm-inv-2041.png")
    print(f"{res['file']}: {res['words']} words, mean confidence {res['mean_conf']}, status: {res['status'].upper()}")
    for x in res["fields"]:
        print(f"  {x['name']:<15} {str(x['value']):<14} conf {x['conf']:.2f}  box {x['box']}  {x['issue']}")
    print("  table:")
    for r in res["table"]:
        print("   ", " | ".join(f"{r[h][0]}" for h in HEADER), f"  [{r['check']}]")
    for r in res["review"]:
        print(f"  REVIEW {r['name']}: {r.get('value')!r} -> {r['reason']}")
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / (Path(res["file"]).stem + ".json")).write_text(json.dumps(res, indent=1))
