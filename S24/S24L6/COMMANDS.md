# Prompt Regression Tests, Adversarial Cases and CI Launch Gates: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Registry, suite, gate

```bash
python evals/prompt_registry.py check
python evals/run_suite.py --version v1
python evals/run_suite.py --version v2
python evals/gate.py --baseline v1 --candidate v2
python evals/gate.py --baseline v1 --candidate v3
```

## 3. Tests

```bash
$env:EVAL_VERSION='v2'; pytest -q tests/test_prompts.py; Remove-Item Env:EVAL_VERSION
pytest -q tests
```

## 4. CI (needs a GitHub repository)

```bash
git switch -c prompt-v3
git add . && git commit -m "prompt: support v3"
git push -u origin prompt-v3
gh pr create --fill
```
