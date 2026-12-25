"""python -m minilab.insights: review insights (local) + an executive summary (LLM if a key is set, else the
recorded sample) + the no-LLM summary (template, same facts). Writes reports/insights.json."""
from __future__ import annotations

import json
import os
from pathlib import Path

from .reviews import SUMMARY_SYSTEM, analyse, local_summary, summary_prompt

HERE = Path(__file__).resolve().parents[1]


def main() -> dict:
    ins = analyse()
    t = ins["tone_training"]
    print(f"{ins['reviews']} reviews, {ins['sentences']} sentences, average {ins['avg_stars']} stars")
    print(f"tone classifier: {t['seed']} seed + {t['weak_from_stars']} weakly labelled sentences; accuracy on 14 hand-labelled sentences {t['check_accuracy']:.2f}")
    print(f"{'aspect':<14} {'mentions':>8} {'complaints':>10} {'avg stars':>9}  top complaint")
    for a in ins["aspects"]:
        print(f"{a['aspect']:<14} {a['mentions']:>8} {a['complaint_share']:>10.0%} {a['avg_stars']:>9}  {a['top_complaint'] or '-'}")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/insights.json").write_text(json.dumps(ins, indent=1), encoding="utf-8")
    prompt = summary_prompt(ins)
    print(f"\nsummary prompt: {len(prompt)} characters of facts (not 120 raw reviews)")
    if os.getenv("GEMINI_API_KEY"):
        from providers import complete
        text, src = complete("gemini", prompt, SUMMARY_SYSTEM, max_tokens=400).text, "live gemini-3.5-flash-lite"
    else:
        text, src = (HERE / "samples" / "insights_summary.md").read_text(encoding="utf-8"), "SAMPLE"
    print(f"\n--- LLM summary ({src}) ---\n{text.strip()}")
    print(f"\n--- no-LLM summary (same facts, no extra wording) ---\n{local_summary(ins)}")
    return ins


if __name__ == "__main__":
    main()
