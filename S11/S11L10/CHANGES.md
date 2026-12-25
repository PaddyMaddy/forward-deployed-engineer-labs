# Changes to these exercise files

- `COMMANDS.md`: `API_BASE_URL=http://127.0.0.1:8000 python ops_tools/console.py` is now `$env:API_BASE_URL="http://127.0.0.1:8000"; python ops_tools/console.py`. The VAR=value prefix is bash only; Windows PowerShell needs $env:API_BASE_URL set first.
- `COMMANDS.md`: `API_BASE_URL=http://127.0.0.1:8000 streamlit run ops_tools/dashboard.py` is now `$env:API_BASE_URL="http://127.0.0.1:8000"; streamlit run ops_tools/dashboard.py`. Same: bash-only env prefix; PowerShell form.
- `COMMANDS.md`: `cp .env.example .env.local` is now `copy .env.example .env.local`. Used the cmd copy command on Windows (cp also works as a PowerShell alias).
