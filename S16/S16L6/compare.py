"""Run every prompt pattern on every provider you have a key for; providers without a key use the recorded sample
answers in samples/ (marked SAMPLE). Checks the answer, then prints tokens, latency and cost per 1,000 tickets."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from patterns import ALL
from providers import DEFAULT_MODELS, available, complete
from tokens_and_cost import cost, prices

HERE = Path(__file__).parent


def check(text: str) -> str:
    """Pass when the answer names the right queue as valid JSON (the last {...} block in the text)."""
    start, end = text.rfind("{"), text.rfind("}")
    try:
        data = json.loads(text[start:end + 1])
    except ValueError:
        return "no JSON" if "network" in text.lower() else "wrong"
    return "PASS" if data.get("queue") == "network" else f"queue={data.get('queue')}"


def run(providers: list[str], pattern: str = "few-shot") -> list[dict]:
    system, user = ALL[pattern]()
    table, rows = prices(), []
    live = set(available())
    for p in providers:
        model = DEFAULT_MODELS[p]
        if p in live and p != "ollama":
            r = complete(p, user, system)
            row = {"provider": p, "model": model, "text": r.text, "in": r.input_tokens, "out": r.output_tokens, "s": round(r.seconds, 2), "source": "live"}
        else:
            rec = json.loads((HERE / "samples" / f"{p}.json").read_text(encoding="utf-8")).get(pattern)
            if rec is None:      # a pattern you added yourself has no recorded sample: this row needs a key (or a live Ollama)
                print(f"{p}: no sample for '{pattern}', skipped")
                continue
            row = {"provider": p, "model": model, **rec, "source": "SAMPLE"}
        row["check"] = check(row["text"])
        row["usd_per_1k"] = round(cost(f"{p}/{model}", row["in"], row["out"], table) * 1000, 4)
        rows.append(row)
    return rows


if __name__ == "__main__":
    pattern = sys.argv[1] if len(sys.argv) > 1 else "few-shot"
    which = [p for p in DEFAULT_MODELS if p != "local"]
    print(f"pattern: {pattern}")
    print(f"{'provider':<10} {'model':<24} {'check':<10} {'in':>5} {'out':>4} {'sec':>5} {'$ / 1k tickets':>14}  source")
    for r in run(which, pattern):
        print(f"{r['provider']:<10} {r['model']:<24} {r['check']:<10} {r['in']:>5} {r['out']:>4} {r['s']:>5} {r['usd_per_1k']:>14.4f}  {r['source']}")
