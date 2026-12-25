# Changes to these exercise files

- `COMMANDS.md`: `curl -s localhost:8000/jobs/<id>` is now `curl.exe -s localhost:8000/jobs/$id`. Curl.exe in PowerShell; $id was set by the previous command.
- `COMMANDS.md`: `bash make_secret.sh` is now `& "C:\Program Files\Git\bin\bash.exe" make_secret.sh   (with the fixed make_secret.sh)`. On Windows bash is the WSL launcher; Git bash runs the script.
- `COMMANDS.md`: `make_secret.sh: python3 -c "import secrets; ..."` is now `python -c "import secrets; print(secrets.token_urlsafe(24))" > secrets/db_password.txt`.
- `COMMANDS.md`: corrected; the corrected file is in this folder. PowerShell: curl is Invoke-WebRequest and its quoting breaks JSON; use curl.exe, pipe the body in, and keep the id in $id for the next command.
- `COMMANDS.md`: `(missing from COMMANDS.md) docker compose exec api python -c ...` is now `docker compose exec api python -c "import socket; socket.create_connection(('db', 5432), 3); print('api to db:5432 ok')"`. The video shows the api reaching db on 5432, but COMMANDS.md has only the worker test; this command was added for the demo.
