"""Did quantization hurt quality? Compare variants of the same model on the same eval set.

Category task: accuracy and macro-F1 of the predicted ticket category. Answer task: BLEU (sacreBLEU) and ROUGE-L
(rouge-score) of each answer against the reference answer. Lexical scores only show drift; read the answers too.
Usage: python quality.py --eval data/eval_set.jsonl --outputs data/sample_outputs_illustrative.jsonl
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import sacrebleu
from rouge_score import rouge_scorer


def macro_f1(gold: list[str], pred: list[str]) -> float:
    labels = sorted(set(gold) | set(pred))
    f1s = []
    for lab in labels:
        tp = sum(g == p == lab for g, p in zip(gold, pred))
        fp = sum(p == lab and g != lab for g, p in zip(gold, pred))
        fn = sum(g == lab and p != lab for g, p in zip(gold, pred))
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1s.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
    return sum(f1s) / len(f1s)


def evaluate(eval_path: str, outputs_path: str) -> dict:
    ref = {}
    for line in Path(eval_path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            ref[r["id"]] = r
    by_variant: dict[str, list[dict]] = defaultdict(list)
    for line in Path(outputs_path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            o = json.loads(line)
            by_variant[o["variant"]].append(o)
    scorer = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
    report = {}
    for variant, outs in by_variant.items():
        outs = [o for o in outs if o["id"] in ref]
        gold = [ref[o["id"]]["category"] for o in outs]
        pred = [o.get("category", "") for o in outs]
        hyps = [o["answer"] for o in outs]
        refs = [ref[o["id"]]["messages"][2]["content"] for o in outs]
        report[variant] = {
            "n": len(outs),
            "category_accuracy": round(sum(g == p for g, p in zip(gold, pred)) / len(outs), 3),
            "category_macro_f1": round(macro_f1(gold, pred), 3),
            "bleu": round(sacrebleu.corpus_bleu(hyps, [refs]).score, 1),
            "rougeL_f": round(sum(scorer.score(r, h)["rougeL"].fmeasure for r, h in zip(refs, hyps)) / len(outs), 3),
        }
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", default="data/eval_set.jsonl")
    ap.add_argument("--outputs", default="data/sample_outputs_illustrative.jsonl")
    a = ap.parse_args()
    rep = evaluate(a.eval, a.outputs)
    print(f"{'variant':<10}{'n':>3}{'acc':>7}{'macroF1':>9}{'BLEU':>7}{'ROUGE-L':>9}")
    for v, m in rep.items():
        print(f"{v:<10}{m['n']:>3}{m['category_accuracy']:>7}{m['category_macro_f1']:>9}{m['bleu']:>7}{m['rougeL_f']:>9}")
