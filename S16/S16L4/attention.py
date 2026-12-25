"""Attention weights: which earlier tokens each token looks at. Saves a heatmap and a BertViz page."""
from __future__ import annotations

from pathlib import Path

import torch

from model_loader import load

OUT = Path(__file__).parent / "outputs"
TEXT = "Maddy said the laptop was hot because it ran all night"
PRONOUN, NOUN = "it", "laptop"                    # two words of TEXT: change them together with the sentence


def attentions(text: str):
    tok, model = load()
    enc = tok(text, return_tensors="pt")
    with torch.no_grad():
        out = model(**enc, output_attentions=True)
    return tok.convert_ids_to_tokens(enc.input_ids[0]), out.attentions   # tuple: one (1, heads, tokens, tokens) per layer


def strongest(tokens: list[str], attn: tuple, query: int, layer: int, skip_first: bool = False) -> list[tuple[str, float]]:
    """Average the heads of one layer and list what token `query` attends to most.
    skip_first=True ignores position 0, the "attention sink" many models park spare attention on."""
    row = attn[layer][0, :, query].mean(0).clone()
    if skip_first:
        row[0] = -1.0
    p, idx = row.topk(3)
    return [(tokens[int(i)], round(float(x), 2)) for x, i in zip(p, idx)]


def heads_linking(attn: tuple, query: int, target: int, k: int = 3) -> list[tuple[int, int, float]]:
    """Search every layer and head for the ones where `query` attends most to `target` (e.g. 'it' -> 'laptop')."""
    scores = [(lyr, h, float(a[0, h, query, target])) for lyr, a in enumerate(attn) for h in range(a.shape[1])]
    return [(lyr, h, round(w, 2)) for lyr, h, w in sorted(scores, key=lambda x: -x[2])[:k]]


def is_causal(attn: tuple) -> bool:
    """A decoder never looks ahead: everything above the diagonal is (almost) zero."""
    a = attn[0][0]
    return bool(torch.triu(a, diagonal=1).abs().max() < 1e-6)


def main(layer: int | None = None, head: int | None = None) -> None:
    tokens, attn = attentions(TEXT)
    clean = [t.replace("Ġ", " ").strip() or t for t in tokens]
    print(f"{len(attn)} layers x {attn[0].shape[1]} heads; matrix per head {tuple(attn[0].shape[2:])}; causal mask respected: {is_causal(attn)}")
    q = clean.index(PRONOUN)
    print("tokens:", clean)
    for lyr in (2, 20, len(attn) - 1):
        print(f"layer {lyr:>2}: '{PRONOUN}' attends most to {strongest(clean, attn, q, lyr)}  without the sink: {strongest(clean, attn, q, lyr, True)}")
    best = heads_linking(attn, q, clean.index(NOUN))
    print(f"heads where '{PRONOUN}' looks at '{NOUN}' most (layer, head, weight):", best)
    if layer is None:
        layer, head = best[0][0], best[0][1]
    OUT.mkdir(exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.imshow(attn[layer][0, head].numpy(), cmap="viridis")
    ax.set_xticks(range(len(clean)), clean, rotation=90)
    ax.set_yticks(range(len(clean)), clean)
    ax.set_title(f"Layer {layer}, head {head}: rows = query token, columns = attended token")
    fig.tight_layout()
    fig.savefig(OUT / "attention_heatmap.png", dpi=120)
    from bertviz import head_view
    html = head_view([a[:, :, :, :] for a in attn[-6:]], clean, html_action="return")
    (OUT / "head_view.html").write_text(html.data, encoding="utf-8")
    print("saved outputs/attention_heatmap.png and outputs/head_view.html (last 6 layers; open it in a browser)")


if __name__ == "__main__":
    main()
