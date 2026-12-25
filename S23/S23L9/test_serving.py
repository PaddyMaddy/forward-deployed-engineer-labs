import asyncio
import threading
from pathlib import Path

import yaml

import bench
import cost
import quality
from fake_openai_server import serve

HERE = Path(__file__).parent


def start_server():
    for port in range(9641, 9650):
        try:
            srv = serve(port, first_token_ms=20, token_ms=1)
        except OSError:
            continue
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        return srv, port
    raise RuntimeError("no free port in 9641-9649")


def test_bench_against_practice_server():
    srv, port = start_server()
    try:
        items = bench.load_items(str(HERE / "data" / "eval_set.jsonl"), repeat=3)
        s = asyncio.run(bench.run(f"http://127.0.0.1:{port}", "pm-helpdesk", items, 4, 64, None))
    finally:
        srv.shutdown()
    assert s["requests"] == 12 and s["ok"] == 12 and s["errors"] == 0
    assert 0 < s["ttft_ms_p50"] <= s["latency_ms_p50"] and s["output_tokens_per_s"] > 0


def test_quality_report():
    rep = quality.evaluate(str(HERE / "data" / "eval_set.jsonl"), str(HERE / "data" / "sample_outputs_illustrative.jsonl"))
    assert set(rep) == {"bf16", "q8_0", "q4_k_m"}
    assert rep["bf16"]["category_accuracy"] >= rep["q4_k_m"]["category_accuracy"]
    assert 0 <= rep["q4_k_m"]["rougeL_f"] <= 1 and quality.macro_f1(["a", "b"], ["a", "b"]) == 1.0


def test_cost_estimate():
    c = yaml.safe_load((HERE / "config" / "costs.yaml").read_text(encoding="utf-8"))
    e = cost.estimate(c)
    assert e["training_cost"] == round(0.99 * 0.5 * 4, 2) and e["gpus_needed"] == 1
    c["traffic"]["requests_per_day"] = 2_000_000
    assert cost.estimate(c)["cheaper"] == "self-hosted"
