# Fine-Tuning with Hugging Face, PEFT and the Trainer API: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Laptop: smoke run on CPU

```bash
uv venv; .venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
python train_sft.py --config config/sft_smoke.yaml
pytest -q
```

## 2. GPU pod: real run

```bash
bash setup_pod.sh
source .venv/bin/activate                 # the script cannot activate it for your terminal
export HF_HOME=/workspace/hf-cache        # model cache on the volume
python train_sft.py --config config/sft_qwen3_lora.yaml
python chat_with_adapter.py --base Qwen/Qwen3-1.7B --adapter outputs/pm-helpdesk-sft/adapter --merge outputs/pm-helpdesk-sft-merged
```
