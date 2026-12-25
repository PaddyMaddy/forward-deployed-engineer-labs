"""KTO needs unpaired data: one completion with a thumbs-up or thumbs-down label. Convert DPO pairs to that format.

Use it when feedback arrives as single ratings (thumbs up / down in a support chat) instead of A/B comparisons.
Train with `from trl import KTOConfig, KTOTrainer` (same LoRA set-up as DPO). ORPO (SFT + preference in one step,
no reference model) is in `trl.experimental.orpo` in TRL 1.x.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def pairs_to_kto(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        out.append({"prompt": r["prompt"], "completion": r["chosen"], "label": True})
        out.append({"prompt": r["prompt"], "completion": r["rejected"], "label": False})
    return out


if __name__ == "__main__":
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "data/pref_train.jsonl")
    rows = [json.loads(l) for l in src.read_text(encoding="utf-8").splitlines() if l.strip()]
    kto = pairs_to_kto(rows)
    dst = src.with_name(src.stem.replace("pref", "kto") + ".jsonl")
    dst.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in kto) + "\n", encoding="utf-8")
    print(f"{len(rows)} pairs -> {len(kto)} KTO rows ({sum(r['label'] for r in kto)} desirable) in {dst}")
