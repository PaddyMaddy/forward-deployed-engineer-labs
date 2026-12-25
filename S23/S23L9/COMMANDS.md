# Quantized Serving with vLLM and Ollama, Benchmarks and Cost: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. GPU pod: AWQ and vLLM

```bash
uv pip install -r requirements-gpu.txt
python awq_quantize.py --model outputs/pm-helpdesk-dpo-merged --out outputs/pm-helpdesk-awq
bash serve_vllm.sh
```

## 2. Laptop: GGUF, llama.cpp and Ollama

```bash
git clone --depth 1 https://github.com/ggml-org/llama.cpp ~/llama.cpp
uv pip install -r ~/llama.cpp/requirements/requirements-convert_hf_to_gguf.txt
bash to_gguf.sh outputs/pm-helpdesk-dpo-merged
llama-server -m gguf/pm-helpdesk-Q4_K_M.gguf --port 9931
ollama create pm-helpdesk -f Modelfile
ollama run pm-helpdesk --think=false "My VPN keeps dropping"
```

## 3. Benchmark (any server)

```bash
python fake_openai_server.py --port 9641
python bench.py --base-url http://127.0.0.1:9641 --repeat 10 --concurrency 8 --save-outputs bench-out.jsonl --variant practice
python bench.py --base-url http://127.0.0.1:8000 --model pm-helpdesk --save-outputs outputs.jsonl --variant awq
python bench.py --base-url http://127.0.0.1:11434 --model pm-helpdesk --save-outputs outputs.jsonl --variant q4_k_m
python bench.py --base-url http://127.0.0.1:9931 --model pm-helpdesk --save-outputs outputs.jsonl --variant llama-server
```

## 4. Quality and cost

```bash
python quality.py
python quality.py --outputs outputs.jsonl
python cost.py
pytest -q
```
