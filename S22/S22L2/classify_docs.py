"""Classify every image in data/images and score it against data/labels.json.
python classify_docs.py                      local OCR + rules baseline (no key)
python classify_docs.py --provider openai    a vision model (anthropic and gemini work the same way; key needed)
python classify_docs.py --show-request       print the request bodies (image data shortened) without sending them"""
import json
import sys
from pathlib import Path

import baseline_classifier
import vision_requests as vr

HERE = Path(__file__).parent
LABELS = json.loads((HERE / "data" / "labels.json").read_text())
PROMPT = (HERE / "prompts" / "classify.txt").read_text()


def main(provider: str = "baseline"):
    ok = 0
    for name, label in LABELS.items():
        path = HERE / "data" / "images" / name
        if provider == "baseline":
            res = baseline_classifier.classify(path)
        else:
            b64, mime, _ = vr.prepare_image(path)
            res = vr.call(provider, getattr(vr, f"build_{provider}")(b64, mime, PROMPT))
        ok += res.doc_type == label
        flag = "" if res.readable else "  -> human review (low OCR confidence)"
        print(f"{name:<32} {res.doc_type:<15} conf {res.confidence:.2f}  {json.dumps(res.key_fields)}{flag}")
    print(f"accuracy {ok}/{len(LABELS)} ({provider})")


if __name__ == "__main__":
    if "--show-request" in sys.argv:
        b64, mime, size = vr.prepare_image(HERE / "data" / "images" / "invoice_pm-inv-2041.png")
        print(f"image {size} {mime}, base64 {len(b64):,} chars")
        for p in ("openai", "anthropic", "gemini"):
            body = json.dumps(getattr(vr, f"build_{p}")(b64, mime, PROMPT)).replace(b64, b64[:24] + "...")
            print(f"--- {p} ({vr.MODELS[p]}) request body, {len(body):,} chars shown:\n{body[:420]}...")
    else:
        main(sys.argv[sys.argv.index("--provider") + 1] if "--provider" in sys.argv else "baseline")
