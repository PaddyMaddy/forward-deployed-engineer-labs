# Changes to these exercise files

- `COMMANDS.md`: `curl localhost:8083/ (and every curl line)` is now `curl.exe localhost:8083/`. In Windows PowerShell 5.1 curl is an alias of Invoke-WebRequest.
- `COMMANDS.md`: `--data @connector/legacy-source.json` is now `--data "@connector/legacy-source.json"`. An unquoted @name is read as splatting by PowerShell.
- `COMMANDS.md`: `echo $?` is now `$LASTEXITCODE`. In PowerShell $? is True/False, not the exit code.
- `COMMANDS.md`: `bash run_lab.sh` is now `& "C:\Program Files\Git\bin\bash.exe" run_lab.sh`. Bash on Windows starts WSL, which has neither the venv nor the same working folder; Git Bash runs it in place.
