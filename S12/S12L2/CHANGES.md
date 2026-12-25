# Changes to these exercise files

- `COMMANDS.md`: `export AWS_ENDPOINT_URL=http://127.0.0.1:5000   # PowerShell: $env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"` is now `$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"`.
- `COMMANDS.md`: `export AWS_DEFAULT_REGION=us-east-1 AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing` is now `$env:AWS_DEFAULT_REGION="us-east-1"; $env:AWS_ACCESS_KEY_ID="testing"; $env:AWS_SECRET_ACCESS_KEY="testing" (one line each)`. PowerShell form.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Without activating the venv, moto_server, python and pytest in terminals 1 and 2 are not the venv's (README step 2 has the activation; COMMANDS.md lacked it).
- `COMMANDS.md`: `aws ssm get-parameters-by-path ... (AWS CLI assumed installed; not in requirements.txt)` is now `Setup adds: install AWS CLI v2, or `uv pip install awscli` in the venv (no admin rights)`.
- `COMMANDS.md`: corrected; the corrected file is in this folder. In the same shell the dummy keys from step 3 are environment credentials, which boto3 uses before AWS_PROFILE, so the real-AWS run would fail with invalid keys.
- `docs/service-map.md`: `| Serverless containers | ECS on Fargate / App Runner | ... | Hosted LLMs | ... | Vertex AI |` is now `ECS on Fargate / Amazon ECS Express Mode (App Runner is closed to new customers); Gemini Enterprise Agent Platform (formerly Vertex AI); dated December 2026`.
