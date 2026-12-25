"""python -m nnlab [text|sequence|image|all]: train, compare with the baseline, write reports/summary.md."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import torch

from . import image, sequence, text

TASKS = {"text": text.run, "sequence": sequence.run, "image": image.run}


def main(argv: list[str]) -> list[dict]:
    torch.set_num_threads(2)
    which = argv[0] if argv else "all"
    rows = []
    for name, run in TASKS.items():
        if which not in (name, "all"):
            continue
        t0 = time.perf_counter()
        r = run()
        r["seconds"] = round(time.perf_counter() - t0, 1)
        rows.append(r)
        print(f"{r['task']:<26} baseline {r['baseline_acc']:.3f} ({r['baseline']})  NN {r['nn_acc']:.3f} ({r['nn']}, {r['params']:,} params, {r['seconds']} s)")
        if name == "text":
            print(f"   hand-written check set (new wording, {20} tickets): baseline {r['check_baseline_acc']:.2f}  NN {r['check_nn_acc']:.2f}")
            for t in ("My laptop screen is flickering", "Charged twice for the same order", "Cannot connect to VPN from home"):
                print(f"   '{t}' -> {text.classify(r, t)}")
    out = Path("reports")
    out.mkdir(exist_ok=True)
    lines = ["# nnlab results", "", "| Task | Train / test | Baseline | Baseline acc | Neural network | NN acc |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['task']} | {r['n_train']} / {r['n_test']} | {r['baseline']} | {r['baseline_acc']:.3f} | {r['nn']} | {r['nn_acc']:.3f} |" for r in rows]
    for r in rows:
        if "check_nn_acc" in r:
            lines += ["", f"Text, hand-written check set with new wording: baseline {r['check_baseline_acc']:.2f}, neural network {r['check_nn_acc']:.2f}."]
    lines += ["", "A neural network earns its place only where it beats the simple baseline on held-out data, including data worded differently from training."]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote reports/summary.md")
    return rows


if __name__ == "__main__":
    main(sys.argv[1:])
