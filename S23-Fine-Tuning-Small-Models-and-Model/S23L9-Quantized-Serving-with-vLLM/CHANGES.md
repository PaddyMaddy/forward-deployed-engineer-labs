# Changes to these exercise files

- `COMMANDS.md`: `python bench.py --base-url http://127.0.0.1:9641 --repeat 10 --concurrency 8` is now `python bench.py --base-url http://127.0.0.1:9641 --repeat 10 --concurrency 8 --save-outputs bench-out.jsonl --variant practice`.
- `requirements.txt` now lists only the laptop packages. The GPU-pod packages (`vllm`, `llmcompressor`, `transformers`, `datasets`) were listed twice, and they cannot be installed on a laptop without a GPU; they stay in `requirements-gpu.txt`, which is the file the GPU-pod steps use.
