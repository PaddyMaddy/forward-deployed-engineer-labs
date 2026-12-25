"""Will the quantized model fit and run on this CPU-only machine? Size estimate per GGUF type, compared with free RAM.

Bits per weight are the llama.cpp averages for each type (k-quants mix block types, so Q4_K_M is about 4.9, not 4).
Usage: python cpu_fit.py --params 2.03e9        (Qwen3-1.7B has about 2.03 billion parameters with embeddings)
"""
from __future__ import annotations

import argparse
import os

BITS = {"F16": 16.0, "Q8_0": 8.5, "Q6_K": 6.56, "Q5_K_M": 5.69, "Q4_K_M": 4.89}


def sizes(params: float, ctx_overhead_gb: float = 0.6) -> dict[str, float]:
    return {k: round(params * b / 8 / 1e9 + ctx_overhead_gb, 2) for k, b in BITS.items()}


def total_ram_gb() -> float:
    return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9 if hasattr(os, "sysconf") else 0.0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", type=float, default=2.03e9)
    ap.add_argument("--ram-gb", type=float, help="RAM to plan for (default: this machine's RAM)")
    a = ap.parse_args()
    ram = a.ram_gb or total_ram_gb()
    print(f"RAM: {ram:.1f} GB (keep about 40% for the OS and other apps)")
    for k, gb in sizes(a.params).items():
        verdict = "fits" if gb <= 0.6 * ram else "too big"
        print(f"{k:<7} ~{gb:>5.2f} GB incl. 4k context  -> {verdict}")
