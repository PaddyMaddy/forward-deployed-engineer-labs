"""Autoregressive generation, one token at a time, then the same result from model.generate()."""
from __future__ import annotations

import torch

from model_loader import load


@torch.no_grad()
def greedy_loop(model, input_ids: torch.Tensor, steps: int) -> tuple[torch.Tensor, list[tuple[int, float]]]:
    """Each step: run the whole sequence, take the most likely next token, append it, repeat."""
    ids, picked = input_ids, []
    for _ in range(steps):
        logits = model(ids).logits[0, -1]
        probs = torch.softmax(logits, dim=-1)
        nxt = int(probs.argmax())
        picked.append((nxt, float(probs[nxt])))
        ids = torch.cat([ids, torch.tensor([[nxt]])], dim=1)
    return ids, picked


def main(steps: int = 12) -> None:
    tok, model = load()
    messages = [{"role": "system", "content": "You are a helpful IT support assistant. Answer in one short sentence."},
                {"role": "user", "content": "My laptop battery is swelling. What should I do?"}]
    prompt = tok.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    input_ids = prompt["input_ids"]
    print(f"prompt: {input_ids.shape[1]} tokens (chat template adds the role markers)")
    ids, picked = greedy_loop(model, input_ids, steps)
    for i, (t, p) in enumerate(picked, 1):
        print(f"step {i:>2}: {tok.decode([t])!r:<14} p={p:.2f}")
    mine = tok.decode(ids[0, input_ids.shape[1]:])
    ref = model.generate(input_ids, attention_mask=prompt["attention_mask"], max_new_tokens=steps, do_sample=False)
    theirs = tok.decode(ref[0, input_ids.shape[1]:])
    print("my loop:   ", repr(mine))
    print("generate():", repr(theirs), "-> identical" if mine == theirs else "-> DIFFERENT")


if __name__ == "__main__":
    main()
