# Align a Chatbot and Run a Quantized Model Offline on CPU: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Hugging Face Datasets, Hugging Face Transformers, Ollama, PEFT, TRL; GPU cloud (RunPod), llama.cpp, vLLM as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Take a chatbot from raw preference data to an aligned, quantized model that answers offline on a normal laptop.

## What's inside
| Folder / file | What it is |
|---|---|
| `chat_template_check.py` | Training vs inference template check |
| `align_pipeline.py` | The whole alignment pipeline |
| `train_sft.py, train_dpo.py, chat_with_adapter.py` | Building blocks from the lecture "Fine-Tuning with Hugging Face, PEFT and the Trainer API" and the lecture "Preference Optimization with DPO" |
| `cpu_fit.py` | Will the model fit in RAM? |
| `config/` | Smoke and GPU configs |
| `prompts/` | Behavior checks |
| `data/` | SFT and preference data |
| `offline/` | GGUF + Ollama offline set-up |
| `test_lab.py` | Tests |
| `requirements*.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Building and Cleaning an Instruction-Tuning Dataset", "Fine-Tuning with Hugging Face, PEFT and the Trainer API", "Preference Optimization with DPO", "Quantized Serving with vLLM and Ollama, Benchmarks and Cost"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the offline part install Ollama and get llama.cpp (see the lecture "Quantized Serving with vLLM and Ollama, Benchmarks and Cost").

## Steps (same order as the video)
1. Run the template check and read both texts.
2. Run the pipeline on CPU (smoke) and read report.json.
3. Run it on the GPU pod with lab_gpu.yaml; copy outputs/lab/aligned to your laptop.
4. Check the fit: `python cpu_fit.py --params 1.72e9 --ram-gb 16`.
5. Turn the network off, then run `bash offline/build_offline.sh`: it builds the GGUF and the Ollama model and asks two questions.

## Expected output
```
=== prompt is a prefix of the training text: True
=== tokens: 120 in the row, 64 learned (assistant part only)

{
 "sft": {"train_loss": 11.93, "eval_loss_before": 11.9298, "eval_loss_after": 11.9297},
 "dpo_eval_after": {"eval_loss": 0.6925, "eval_rewards/accuracies": 0.75, "eval_rewards/margins": 0.00129, "eval_rewards/chosen": 0.00092, "eval_rewards/rejected": -0.00037},
 "final_model": "outputs/lab-smoke/aligned",
 "checks_passed": "0/5"
}
(smoke run with random weights: 0/5 checks is expected; the GPU run with Qwen3-1.7B is where the checks pass)
```

## Troubleshooting
- The served model starts with <think> text -> Serve with thinking off (`--think=false`, `think=False`, or enable_thinking=False), as in training
- ollama create: invalid file -> Check the FROM path in offline/Modelfile is relative to the Modelfile's folder
- Offline chat still downloads something -> Set HF_HUB_OFFLINE=1 and use Ollama's local model; nothing else should reach the network

## Try it yourself
- Add two behavior checks of your own and rerun.
- Compare Q4_K_M and Q8_0 offline: speed and the five checks.
- Run with the network off and confirm with your OS network monitor that no traffic leaves.

## What this lab covers
Take a chatbot from raw preference data to an aligned, quantized model that answers offline on a normal laptop.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Laptop: smoke run
2. GPU pod: real run
3. Laptop: offline CPU

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, the real run needs a paid GPU pod
- SIM, the offline run needs the aligned model made on the paid GPU pod

See `CHANGES.md` for what was corrected compared with the first version of these files.
