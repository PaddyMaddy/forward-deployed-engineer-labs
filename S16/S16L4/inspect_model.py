"""What is inside a transformer, and what one forward pass returns."""
import torch

from model_loader import MODEL_ID, load


def top_next_tokens(tok, logits: torch.Tensor, k: int = 5) -> list[tuple[str, float]]:
    probs = torch.softmax(logits, dim=-1)
    p, ids = probs.topk(k)
    return [(tok.decode([int(i)]), round(float(x), 3)) for x, i in zip(p, ids)]


def main() -> None:
    tok, model = load()
    c = model.config
    n = sum(p.numel() for p in model.parameters())
    print(f"{MODEL_ID}: {c.num_hidden_layers} layers, {c.num_attention_heads} attention heads, hidden size {c.hidden_size}, "
          f"vocabulary {c.vocab_size:,}, {n / 1e6:.1f}M parameters, context {c.max_position_embeddings:,} tokens")
    text = "The laptop battery is swelling, so the ticket goes to the hardware"
    enc = tok(text, return_tensors="pt")
    print("tokens:", tok.convert_ids_to_tokens(enc.input_ids[0]))
    print("ids:   ", enc.input_ids[0].tolist())
    with torch.no_grad():
        out = model(**enc)
    print("logits shape (batch, tokens, vocabulary):", tuple(out.logits.shape))
    print("most likely next tokens:", top_next_tokens(tok, out.logits[0, -1]))


if __name__ == "__main__":
    main()
