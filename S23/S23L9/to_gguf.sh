#!/usr/bin/env bash
# Convert the merged model to GGUF, quantize it for CPU / Ollama, and benchmark it with llama.cpp.
# Needs a llama.cpp checkout (for the converter) and its binaries (release zip or your own build): see COMMANDS.md.
set -euo pipefail
MODEL_DIR=${1:-outputs/pm-helpdesk-dpo-merged}
LLAMA_CPP=${LLAMA_CPP:-$HOME/llama.cpp}
mkdir -p gguf
python "$LLAMA_CPP/convert_hf_to_gguf.py" "$MODEL_DIR" --outfile gguf/pm-helpdesk-f16.gguf --outtype f16
llama-quantize gguf/pm-helpdesk-f16.gguf gguf/pm-helpdesk-Q8_0.gguf Q8_0
llama-quantize gguf/pm-helpdesk-f16.gguf gguf/pm-helpdesk-Q4_K_M.gguf Q4_K_M
ls -lh gguf/
# prompt processing (pp) and generation (tg) speed in tokens/s, CPU only (-ngl 0)
llama-bench -m gguf/pm-helpdesk-f16.gguf -m gguf/pm-helpdesk-Q8_0.gguf -m gguf/pm-helpdesk-Q4_K_M.gguf -p 512 -n 128 -ngl 0
