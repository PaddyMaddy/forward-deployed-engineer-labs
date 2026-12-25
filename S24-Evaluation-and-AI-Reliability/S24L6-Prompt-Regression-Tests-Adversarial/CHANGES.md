# Changes to these exercise files

- `COMMANDS.md`: `EVAL_VERSION=v2 pytest -q tests/test_prompts.py` is now `$env:EVAL_VERSION='v2'; pytest -q tests/test_prompts.py; Remove-Item Env:EVAL_VERSION`. Windows PowerShell 5.1 has no VAR=value prefix; the variable must be removed before the default-version run.
