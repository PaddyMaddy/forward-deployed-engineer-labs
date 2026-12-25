"""Optional: look inside the embedding model (a small BERT) with BertViz: which words attend to 'gift' or 'verify'.
Writes reports/attention_<n>.html; open it in a browser."""
import sys
from pathlib import Path

import torch
from bertviz import head_view
from transformers import AutoModel, AutoTokenizer

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main(text: str) -> Path:
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL, attn_implementation="eager")
    enc = tok(text, return_tensors="pt")
    with torch.no_grad():
        att = model(**enc, output_attentions=True).attentions
    tokens = tok.convert_ids_to_tokens(enc.input_ids[0])
    Path("reports").mkdir(exist_ok=True)
    out = Path("reports") / f"attention_{len(list(Path('reports').glob('attention_*.html'))) + 1}.html"
    out.write_text(head_view(att, tokens, html_action="return").data, encoding="utf-8")
    print(f"{len(att)} layers x {att[0].shape[1]} heads over {len(tokens)} tokens -> {out}")
    return out


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "URGENT: buy gift cards for a client today and keep it confidential")
