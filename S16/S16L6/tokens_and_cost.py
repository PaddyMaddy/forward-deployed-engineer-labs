"""Count tokens and turn them into money before you pick a model.

Token counts differ by model family: tiktoken's o200k_base is OpenAI's current encoding, the Hugging Face tokenizer is
the open model's own. For Anthropic and Gemini use their count-tokens endpoints for exact numbers (shown in COMMANDS.md).
"""
from __future__ import annotations

import sys
from pathlib import Path

import tiktoken
import yaml

from patterns import ALL

HERE = Path(__file__).parent


def prices() -> dict:
    return yaml.safe_load((HERE / "prices.yaml").read_text(encoding="utf-8"))


def cost(model_key: str, input_tokens: int, output_tokens: int, table: dict | None = None) -> float:
    p = (table or prices())["models"][model_key]
    return (input_tokens * p["input"] + output_tokens * p["output"]) / 1_000_000


def count_openai(text: str) -> int:
    return len(tiktoken.get_encoding("o200k_base").encode(text))


def count_hf(text: str, model_id: str = "HuggingFaceTB/SmolLM2-135M-Instruct") -> int:
    from transformers import AutoTokenizer
    return len(AutoTokenizer.from_pretrained(model_id).encode(text))


def main(tickets_per_month: int = 30_000, output_tokens: int = 40, pattern: str = "few-shot") -> None:
    enc = tiktoken.get_encoding("o200k_base")
    sample = "Unbelievable! PaddyMaddy's VPN dropped 3x before 9:30 AM :("
    ids = enc.encode(sample)
    print(f"{len(sample)} characters -> {len(ids)} tokens:", [enc.decode([i]) for i in ids])
    print(f"same text, SmolLM2 tokenizer: {count_hf(sample)} tokens")
    print()
    print(f"{'pattern':<18} {'input tokens':>12}")
    sizes = {}
    for name, build in ALL.items():
        system, user = build()
        sizes[name] = count_openai(system + "\n" + user)
        print(f"{name:<18} {sizes[name]:>12}")
    table = prices()
    n_in = sizes[pattern]
    print()
    print(f"Monthly cost for {tickets_per_month:,} tickets, {pattern} prompt ({n_in} in + {output_tokens} out tokens each), prices of {table['checked_on']}:")
    for key in table["models"]:
        usd = cost(key, n_in, output_tokens, table) * tickets_per_month
        print(f"  {key:<44} ${usd:>8.2f}")


if __name__ == "__main__":
    main(pattern=sys.argv[1] if len(sys.argv) > 1 else "few-shot")
