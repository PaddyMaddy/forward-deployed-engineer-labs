# Changes to these exercise files

- `COMMANDS.md`: `bash make_secret.sh` is now `& "C:\Program Files\Git\bin\bash.exe" make_secret.sh   (with the fixed make_secret.sh)`. On Windows bash is the WSL launcher; Git bash runs the script.
- `COMMANDS.md`: `curl -s localhost:8000/jobs/<id>` is now `curl.exe -s localhost:8000/jobs/$id`. Curl.exe in PowerShell; $id was set by the previous command.
