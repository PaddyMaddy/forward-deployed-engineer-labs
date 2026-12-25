"""Load a small open transformer once and share it (first run downloads about 270 MB to the Hugging Face cache)."""
from __future__ import annotations

import os
from functools import lru_cache

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = os.getenv("MODEL_ID", "HuggingFaceTB/SmolLM2-135M-Instruct")


@lru_cache(maxsize=1)
def load(attn: str = "eager"):
    """attn="eager" makes the model return attention weights (the fast "sdpa" kernels do not)."""
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32, attn_implementation=attn)
    model.eval()
    return tok, model
