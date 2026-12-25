# Quantized Serving with vLLM and Ollama, Benchmarks and Cost: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match vLLM, Ollama, llama.cpp as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Shrink a fine-tuned model, serve it on a GPU and on a CPU, and decide with numbers (speed, quality, cost) which option a customer should run.

## What's inside
| Folder / file | What it is |
|---|---|
| `awq_quantize.py, serve_vllm.sh` | GPU path: AWQ 4-bit and vLLM |
| `to_gguf.sh, Modelfile` | CPU path: GGUF with llama.cpp and Ollama |
| `bench.py` | Benchmark client |
| `fake_openai_server.py` | Practice server for the benchmark (not a model) |
| `quality.py` | Quality check per variant |
| `cost.py, config/costs.yaml` | Cost estimate (sample prices) |
| `data/` | Eval set and illustrative outputs |
| `test_serving.py` | Tests |
| `requirements*.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Preference Optimization with DPO" (the merged aligned model outputs/pm-helpdesk-dpo-merged)
- The lecture "Serving Models Efficiently: Quantization, Compression and Cost" (quantization theory)
- Optional: a GPU pod (vLLM / AWQ) and llama.cpp + Ollama installed locally

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. GPU part: a pod with the merged model from the lecture "Preference Optimization with DPO". CPU part: llama.cpp (release binaries or your own build) and Ollama.

## Steps (same order as the video)
1. Quantize with AWQ and serve with vLLM on the pod; run `vllm bench serve`.
2. Convert to GGUF, quantize to Q8_0 and Q4_K_M, run llama-bench.
3. Create the Ollama model and chat with it.
4. Run bench.py against the practice server, then against your real servers with --save-outputs.
5. Run quality.py on your outputs.
6. Put your measured tokens/s and current prices in config/costs.yaml and run cost.py.

## Expected output
```
{
 "requests": 40,
 "ok": 40,
 "errors": 0,
 "concurrency": 8,
 "ttft_ms_p50": 41.9,
 "ttft_ms_p95": 48.3,
 "latency_ms_p50": 145.9,
 "latency_ms_p95": 168.9,
 "output_tokens": 970,
 "output_tokens_per_s": 768.0,
 "wall_s": 1.26,
 "error_samples": []
}
variant     n    acc  macroF1   BLEU  ROUGE-L
bf16        4    1.0      1.0   60.6    0.797
q8_0        4    1.0      1.0   56.0    0.772
q4_k_m      4   0.75      0.6   25.9    0.549
{
 "training_cost": 1.98,
 "monthly_output_tokens_M": 109.5,
 "gpus_needed": 1,
 "self_hosted_per_month": 722.7,
 "self_hosted_per_M_output_tokens": 6.6,
 "api_per_month": 120.45,
 "break_even_requests_per_day": 120000,
 "cheaper": "hosted API"
}
(timings from the practice server vary from run to run)
```

## Troubleshooting
- bench.py: errors on every request against Ollama -> Use the base URL without /v1 (bench.py adds /v1/chat/completions) and the model name from `ollama list`
- convert_hf_to_gguf.py: unknown architecture -> Update your llama.cpp checkout; new model families are added often
- vLLM: out of memory at start -> Lower --max-model-len or --gpu-memory-utilization

## Try it yourself
- Add a Q5_K_M file and place it in the quality and speed table.
- Raise busy_share in costs.yaml to 0.7 and see the break-even point move.
- Benchmark at concurrency 1, 8 and 32 and plot tokens/s.

## What this lab covers
Shrink a fine-tuned model, serve it on a GPU and on a CPU, and decide with numbers (speed, quality, cost) which option a customer should run.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. GPU pod: AWQ and vLLM
2. Laptop: GGUF, llama.cpp and Ollama
3. Benchmark (any server)
4. Quality and cost

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, AWQ quantization and vLLM serving need a paid GPU pod
- SIM, GGUF, llama.cpp and Ollama runs need the tuned model, which only the paid GPU run produces

See `CHANGES.md` for what was corrected compared with the first version of these files.
