# Changes to these exercise files

- `COMMANDS.md`: `cd service && python app/train.py data/tickets.csv model && cd ..` is now `cd service; python app/train.py data/tickets.csv model; cd ..`. Windows PowerShell 5.1 has no && operator.
- `COMMANDS.md`: `cd tests && pytest -q && cd ..` is now `cd tests; pytest -q; cd ..`. Windows PowerShell 5.1 has no && operator.
- `COMMANDS.md`: `cd service && MODEL_DIR=model WARMUP_SECONDS=3 uvicorn --app-dir app main:app --port 8000` is now `cd service; $env:MODEL_DIR='model'; $env:WARMUP_SECONDS='3'; uvicorn --app-dir app main:app --port 8000`. PowerShell sets environment variables with $env:NAME='value'; the VAR=value prefix is bash only.
- `COMMANDS.md`: `docker build -t paddymaddy/ai-triage:1.0.0 service` is now `docker build --progress=plain -t paddymaddy/ai-triage:1.0.0 service`. The default BuildKit view collapses finished steps, so the train stage's accuracy line disappears; --progress=plain keeps it in the output.
- `COMMANDS.md`: `export API_TOKEN=$(kubectl -n paddymaddy-ai get secret triage-secrets -o jsonpath='{.data.API_TOKEN}' | base64 -d)` is now `$env:API_TOKEN = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String((kubectl -n paddymaddy-ai get secret triage-secrets -o jsonpath='{.data.API_TOKEN}')))`. Base64 -d does not exist on Windows.
