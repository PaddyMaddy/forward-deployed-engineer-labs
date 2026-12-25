# Changes to these exercise files

- `COMMANDS.md`: `export AWS_ENDPOINT_URL=http://127.0.0.1:5000` is now `$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"`.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Without activating the environment, python, moto_server and pytest in terminals 1 and 2 are not the venv's (moto_server is not found at all).
- `COMMANDS.md`: now has `Remove-Item Env:AWS_ENDPOINT_URL; $env:USE_REAL_AWS="1"; python cost_report.py --aws --start 2026-11-16 --end 2026-11-30 (bash form kept)`. Unset and the VAR=value prefix are bash only.
- `COMMANDS.md`: `bash commands/azure-gcp-budgets.sh` is now `replace the placeholders in commands/azure-gcp-budgets.sh with your own IDs and run its commands one at a time after az login / gcloud auth login`. The file holds placeholders (<subscription-id>, <storage-account-resource-id>, <billing-account-id>), so running it as a script fails; bash is not in Windows PowerShell.
