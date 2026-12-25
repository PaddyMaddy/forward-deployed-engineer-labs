# Fine-Tuning with Hugging Face, PEFT and the Trainer API: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Hugging Face Transformers, PEFT, TRL; GPU cloud (RunPod) as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Fine-tune an open model with LoRA and QLoRA: prove the pipeline on your laptop's CPU, then run it for real on a rented GPU.

## What's inside
| Folder / file | What it is |
|---|---|
| `train_sft.py` | The training script |
| `chat_with_adapter.py` | Compare base vs tuned; merge the adapter |
| `config/` | Smoke (CPU) and real (GPU) configs |
| `data/` | Train and test conversations |
| `setup_pod.sh` | Prepares a RunPod GPU pod |
| `test_sft_smoke.py` | Smoke test |
| `requirements*.txt` | Packages for laptop and pod |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Building and Cleaning an Instruction-Tuning Dataset" (the datasets used here)
- The lecture "Efficient Training: LoRA, QLoRA and Preference Optimization" (LoRA, QLoRA, theory)
- A RunPod account with credit for the GPU part (optional)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the GPU part: create a RunPod account, add credit, and deploy a pod (see Steps).

## Steps (same order as the video)
1. Read the two configs and `train_sft.py`.
2. Run the smoke run on CPU and `pytest -q`.
3. Deploy a GPU pod, upload this folder, run `bash setup_pod.sh`, then `source .venv/bin/activate` and `export HF_HOME=/workspace/hf-cache` in the same terminal.
4. Run the real training.
5. Compare base and tuned answers; merge the adapter.
6. Stop or terminate the pod.

## Expected output
```
trainable params: 5,504 || all params: 2,441,192 || trainable%: 0.2255
...
{
 "model": "trl-internal-testing/tiny-Qwen3ForCausalLM",
 "train_loss": 11.93,
 "eval_loss_before": 11.9298,
 "eval_loss_after": 11.9297,
 "train_runtime_s": 11.0,
 "adapter": "outputs/smoke-sft/adapter"
}
(smoke run: random weights, so the loss does not move; on the GPU with Qwen3-1.7B the eval loss falls each epoch)
```

## Troubleshooting
- ValueError: Your setup doesn't support bf16/gpu -> On CPU use the smoke config (use_cpu: true, bf16: false)
- CUDA out of memory on the pod -> Lower per_device_train_batch_size and raise gradient_accumulation_steps, keep gradient_checkpointing and qlora on
- The tuned model rambles or thinks aloud -> Serve it with the same template as training: enable_thinking=False (chat_with_adapter.py does this)

## Try it yourself
- Train r 8 vs r 32 and compare the eval loss and answers.
- Turn qlora off on a 48 GB GPU and compare speed and memory.
- Log the run with report_to: trackio or mlflow.

## What this lab covers
Fine-tune an open model with LoRA and QLoRA: prove the pipeline on your laptop's CPU, then run it for real on a rented GPU.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Laptop: smoke run on CPU
2. GPU pod: real run

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, needs a paid RunPod account and a rented GPU

See `CHANGES.md` for what was corrected compared with the first version of these files.
