#!/usr/bin/env bash
# Run inside a RunPod GPU Pod (template "Runpod PyTorch", one GPU with 24 GB or more), from the web terminal or SSH.
# Upload this folder first (Jupyter upload, runpodctl send/receive, or git clone of your own repository).
set -euo pipefail
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
pip install -q -U uv
uv venv .venv --system-site-packages        # reuse the CUDA build of PyTorch that ships with the template
source .venv/bin/activate
uv pip install -r requirements-gpu.txt
python -c "import torch; print('CUDA available:', torch.cuda.is_available(), '|', torch.cuda.get_device_name(0))"
# Keep the model cache on the persistent volume so a restarted pod does not download again
export HF_HOME=/workspace/hf-cache
echo "Ready: python train_sft.py --config config/sft_qwen3_lora.yaml"
