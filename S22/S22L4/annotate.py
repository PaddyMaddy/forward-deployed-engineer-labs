"""Draw every OCR word's bounding box on the image, colored by confidence (green >= 0.90, orange >= 0.80, red below),
and the extracted fields in blue. python annotate.py data/images/invoice_pm-inv-2041_scan.png  ->  out/<name>_boxes.png"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from ocr_pipeline import extract, words


def annotate(path) -> Path:
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    ws, _ = words(path)
    for w in ws:
        l, t, wd, h = w.box
        d.rectangle([l, t, l + wd, t + h], outline="green" if w.conf >= 0.9 else "orange" if w.conf >= 0.8 else "red", width=2)
    for f in extract(path)["fields"]:
        if f["box"]:
            l, t, wd, h = f["box"]
            d.rectangle([l - 4, t - 4, l + wd + 4, t + h + 4], outline="blue", width=3)
    out = Path("out") / (Path(path).stem + "_boxes.png")
    out.parent.mkdir(exist_ok=True)
    im.save(out)
    low = sum(w.conf < 0.8 for w in ws)
    print(f"{out}: {len(ws)} word boxes, {low} below 0.80 (red)")
    return out


if __name__ == "__main__":
    annotate(sys.argv[1] if len(sys.argv) > 1 else "data/images/invoice_pm-inv-2041.png")
