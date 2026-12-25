# Preference Optimization with DPO: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Laptop: smoke run

```bash
python train_dpo.py --config config/dpo_smoke.yaml
python to_kto.py
pytest -q
```

## 2. GPU pod: real run

```bash
python train_dpo.py --config config/dpo_qwen3_lora.yaml
python chat_with_adapter.py --base outputs/pm-helpdesk-sft-merged --adapter outputs/pm-helpdesk-dpo/adapter --test data/sft_test.jsonl --merge outputs/pm-helpdesk-dpo-merged
```
