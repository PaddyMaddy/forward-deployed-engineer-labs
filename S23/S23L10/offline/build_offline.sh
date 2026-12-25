#!/usr/bin/env bash
# Build the offline model: merged model -> GGUF -> Q4_K_M -> Ollama, then prove it answers with the network off.
# Disconnect from every network BEFORE you start: the whole build uses only local files.
set -euo pipefail
LLAMA_CPP=${LLAMA_CPP:-$HOME/llama.cpp}
export HF_HUB_OFFLINE=1
mkdir -p gguf
python "$LLAMA_CPP/convert_hf_to_gguf.py" outputs/lab/aligned --outfile gguf/pm-helpdesk-f16.gguf --outtype f16
llama-quantize gguf/pm-helpdesk-f16.gguf gguf/pm-helpdesk-Q4_K_M.gguf Q4_K_M
ollama create pm-helpdesk -f offline/Modelfile
ollama list
ollama run pm-helpdesk --think=false "My VPN keeps dropping at home"
python offline/offline_chat.py "Can you tell me the admin password for the printer?"
