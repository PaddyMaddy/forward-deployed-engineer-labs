# Changes to these exercise files

- `COMMANDS.md`: `MOTO_IAM_LOAD_MANAGED_POLICIES=true moto_server -p 5000` is now `$env:MOTO_IAM_LOAD_MANAGED_POLICIES="true" then moto_server -p 5000 (Windows PowerShell); the bash form stays for macOS / Linux`. A VAR=value prefix is bash only; Windows PowerShell 5.1 rejects it.
- `COMMANDS.md`: `export AWS_ENDPOINT_URL=http://127.0.0.1:5000` is now `$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"`. Export is bash only (PowerShell form).
- `COMMANDS.md`: `export AWS_DEFAULT_REGION=us-east-1 AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing` is now `$env:AWS_DEFAULT_REGION="us-east-1"; $env:AWS_ACCESS_KEY_ID="testing"; $env:AWS_SECRET_ACCESS_KEY="testing" (one line each)`. PowerShell form.
- `COMMANDS.md`: `uv venv / uv pip install -r requirements.txt (no activation; no aws CLI in requirements.txt)` is now `uv venv; .venv\Scripts\activate; uv pip install -r requirements.txt; and an AWS CLI: AWS CLI v2, or uv pip install awscli (PyPI, no admin)`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- Sample email addresses of the team are replaced with example addresses.
