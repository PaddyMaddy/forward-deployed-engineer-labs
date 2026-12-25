# Changes to these exercise files

- `COMMANDS.md`: `cd tests && pytest -q && cd ..` is now `cd tests; pytest -q; cd ..`. Windows PowerShell 5.1 has no && operator.
- `COMMANDS.md`: `TOKEN=$(kubectl -n paddymaddy-ai get secret triage-secrets -o jsonpath='{.data.API_TOKEN}' | base64 -d)` is now `$TOKEN = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String((kubectl -n paddymaddy-ai get secret triage-secrets -o jsonpath='{.data.API_TOKEN}')))`. PowerShell has no base64 -d; .NET does the decode.
