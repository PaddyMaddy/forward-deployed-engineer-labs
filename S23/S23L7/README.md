# Preference Optimization with DPO: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Hugging Face Transformers, PEFT, TRL; GPU cloud (RunPod) as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Teach a fine-tuned model which of two answers people prefer, with DPO, and read the preference metrics to see whether it learned.

## What's inside
| Folder / file | What it is |
|---|---|
| `train_dpo.py` | The DPO training script |
| `to_kto.py` | Converts pairs for KTO |
| `chat_with_adapter.py` | Compare and merge |
| `config/` | Smoke and real configs |
| `data/` | Preference pairs and test questions |
| `test_dpo.py` | Tests |
| `requirements*.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Fine-Tuning with Hugging Face, PEFT and the Trainer API" (SFT and the merged model)
- The lecture "Building and Cleaning an Instruction-Tuning Dataset" (the preference dataset)
- The lecture "Efficient Training: LoRA, QLoRA and Preference Optimization" (DPO theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the GPU part you need the merged SFT model from the lecture "Fine-Tuning with Hugging Face, PEFT and the Trainer API" on your pod.

## Steps (same order as the video)
1. Read a few preference pairs.
2. Read the config and `train_dpo.py`.
3. Run the smoke run and read the before/after table.
4. Convert the pairs for KTO.
5. Run `pytest -q`.
6. On the pod: run the real DPO and compare answers.

## Expected output
```
{
 "model": "trl-internal-testing/tiny-Qwen3ForCausalLM",
 "beta": 0.1,
 "loss_type": ["sigmoid"],
 "train_loss": 0.6925,
 "eval": {
  "eval_loss": {"before": 0.69315, "after": 0.69246},
  "eval_rewards/accuracies": {"before": 0.0, "after": 0.75},
  "eval_rewards/margins": {"before": 0.0, "after": 0.00137},
  "eval_rewards/chosen": {"before": 0.0, "after": 0.00094},
  "eval_rewards/rejected": {"before": 0.0, "after": -0.00043}
 },
 "adapter": "outputs/smoke-dpo/adapter"
}
9 pairs -> 18 KTO rows (9 desirable) in data/kto_train.jsonl
```

## Troubleshooting
- Rewards stay at 0 -> The learning rate is too low for a short run, or the chosen and rejected answers are almost the same
- Accuracy 1.0 but answers get worse -> The policy drifted too far: raise beta, lower the learning rate, train fewer steps; always read real answers

## Try it yourself
- Train with beta 0.05 and 0.5 and compare the margins.
- Try loss_type: [sigmoid, sft] with loss_weights [1.0, 1.0] (RPO-style, keeps the SFT behavior).
- Train KTO on data/kto_train.jsonl with KTOTrainer.

## What this lab covers
Teach a fine-tuned model which of two answers people prefer, with DPO, and read the preference metrics to see whether it learned.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Laptop: smoke run
2. GPU pod: real run

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- No RunPod account or paid credit, and the merged supervised model is not available
- No RunPod account or paid credit

See `CHANGES.md` for what was corrected compared with the first version of these files.
