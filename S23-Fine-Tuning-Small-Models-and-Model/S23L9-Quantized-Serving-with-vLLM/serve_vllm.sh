#!/usr/bin/env bash
# Serve the AWQ model with vLLM's OpenAI-compatible server on the GPU pod, then benchmark it.
set -euo pipefail
vllm serve outputs/pm-helpdesk-awq \
  --served-model-name pm-helpdesk \
  --max-model-len 4096 \
  --gpu-memory-utilization 0.90 \
  --port 8000 &
until curl -sf http://127.0.0.1:8000/v1/models > /dev/null; do sleep 5; done
vllm bench serve --backend openai-chat --base-url http://127.0.0.1:8000 --endpoint /v1/chat/completions \
  --model pm-helpdesk --dataset-name random --random-input-len 600 --random-output-len 180 \
  --num-prompts 400 --max-concurrency 16 --save-result
