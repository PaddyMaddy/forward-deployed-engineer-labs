"""A small instruct model running in-process on the CPU (Hugging Face Transformers). Free, private, weak: good for
learning how sampling settings behave, not for production answers."""
from __future__ import annotations

import os
from functools import lru_cache

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = os.getenv("LOCAL_MODEL_ID", "HuggingFaceTB/SmolLM2-135M-Instruct")


@lru_cache(maxsize=1)
def load():
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32).eval()
    return tok, model


def generate(prompt: str, system: str = "", temperature: float = 0.0, top_p: float | None = None,
             max_new_tokens: int = 60, seed: int | None = None) -> tuple[str, int, int]:
    tok, model = load()
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    enc = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    if seed is not None:
        torch.manual_seed(seed)
    kw = dict(do_sample=temperature > 0, max_new_tokens=max_new_tokens, pad_token_id=tok.eos_token_id)
    if temperature > 0:
        kw |= {"temperature": temperature, "top_p": top_p if top_p is not None else 1.0, "top_k": 0}
    with torch.no_grad():
        out = model.generate(**enc, **kw)
    new = out[0, enc["input_ids"].shape[1]:]
    return tok.decode(new, skip_special_tokens=True).strip(), int(enc["input_ids"].shape[1]), int(len(new))


def next_token_table(prompt: str, temperatures=(0.2, 0.7, 1.0, 1.5), k: int = 5) -> dict[float, list[tuple[str, float]]]:
    """The model's next-token probabilities, re-shaped by temperature: p_i = softmax(logit_i / T)."""
    tok, model = load()
    enc = tok(prompt, return_tensors="pt")
    with torch.no_grad():
        logits = model(**enc).logits[0, -1]
    table = {}
    for t in temperatures:
        p = torch.softmax(logits / t, dim=-1)
        top, ids = p.topk(k)
        table[t] = [(tok.decode([int(i)]), round(float(x), 3)) for x, i in zip(top, ids)]
    return table
