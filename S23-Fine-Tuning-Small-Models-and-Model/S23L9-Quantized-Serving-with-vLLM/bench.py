"""Benchmark any OpenAI-compatible chat endpoint: vLLM, Ollama (/v1), llama-server, or a hosted API.

Measures time to first token (TTFT), end-to-end latency, output tokens per second and errors under concurrency,
and can save the answers for the quality check (quality.py).
Usage: python bench.py --base-url http://127.0.0.1:8000 --model pm-helpdesk --concurrency 8 --save-outputs out.jsonl
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import time
from pathlib import Path

import httpx


def percentile(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    k = (len(xs) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


async def one_request(client: httpx.AsyncClient, model: str, messages: list[dict], max_tokens: int) -> dict:
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0,
            "stream": True, "stream_options": {"include_usage": True}}
    t0 = time.perf_counter()
    ttft, parts, usage = None, [], None
    async with client.stream("POST", "/v1/chat/completions", json=body) as r:
        r.raise_for_status()
        async for line in r.aiter_lines():
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            usage = chunk.get("usage") or usage
            for choice in chunk.get("choices", []):
                piece = (choice.get("delta") or {}).get("content")
                if piece:
                    ttft = ttft if ttft is not None else time.perf_counter() - t0
                    parts.append(piece)
    latency = time.perf_counter() - t0
    tokens = usage["completion_tokens"] if usage else len(parts)
    return {"ttft": ttft if ttft is not None else latency, "latency": latency, "output_tokens": tokens, "text": "".join(parts)}


async def run(base_url: str, model: str, items: list[dict], concurrency: int, max_tokens: int, api_key: str | None) -> dict:
    sem = asyncio.Semaphore(concurrency)
    results: list[dict] = []
    errors: list[str] = []
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    async with httpx.AsyncClient(base_url=base_url, headers=headers, timeout=120) as client:
        async def task(item):
            async with sem:
                try:
                    res = await one_request(client, model, item["messages"], max_tokens)
                    results.append({"id": item["id"], **res})
                except (httpx.HTTPError, json.JSONDecodeError, KeyError) as e:
                    errors.append(f"{item['id']}: {type(e).__name__}")
        t0 = time.perf_counter()
        await asyncio.gather(*(task(i) for i in items))
        wall = time.perf_counter() - t0
    out_tokens = sum(r["output_tokens"] for r in results)
    ms = lambda xs, p: round(1000 * percentile(xs, p), 1) if xs else None  # noqa: E731
    return {"requests": len(items), "ok": len(results), "errors": len(errors), "concurrency": concurrency,
            "ttft_ms_p50": ms([r["ttft"] for r in results], 50), "ttft_ms_p95": ms([r["ttft"] for r in results], 95),
            "latency_ms_p50": ms([r["latency"] for r in results], 50), "latency_ms_p95": ms([r["latency"] for r in results], 95),
            "output_tokens": out_tokens, "output_tokens_per_s": round(out_tokens / wall, 1) if wall else None,
            "wall_s": round(wall, 2), "error_samples": errors[:3], "results": results}


def load_items(path: str, repeat: int) -> list[dict]:
    rows = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    items = [{"id": r["id"], "messages": r["messages"][:2]} for r in rows]
    return [{**it, "id": f"{it['id']}#{n}" if repeat > 1 else it["id"]} for n in range(repeat) for it in items]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8000")
    ap.add_argument("--model", default="pm-helpdesk")
    ap.add_argument("--prompts", default="data/eval_set.jsonl")
    ap.add_argument("--repeat", type=int, default=1, help="send every prompt N times (load test)")
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=200)
    ap.add_argument("--save-outputs", help="JSONL file for quality.py")
    ap.add_argument("--variant", default="candidate", help="label stored with the saved outputs (e.g. q4_k_m)")
    a = ap.parse_args()
    summary = asyncio.run(run(a.base_url, a.model, load_items(a.prompts, a.repeat), a.concurrency, a.max_tokens,
                              os.environ.get("OPENAI_API_KEY")))
    results = summary.pop("results")
    print(json.dumps(summary, indent=1))
    if a.save_outputs:
        with open(a.save_outputs, "a", encoding="utf-8") as fh:
            for r in results:
                fh.write(json.dumps({"id": r["id"], "variant": a.variant, "answer": r["text"]}, ensure_ascii=False) + "\n")
