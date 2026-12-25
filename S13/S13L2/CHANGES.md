# Changes to these exercise files

- `COMMANDS.md`: `bash run-hardened.sh` is now `$env:MSYS_NO_PATHCONV=1; & "C:\Program Files\Git\bin\bash.exe" run-hardened.sh`. On Windows, bash is the WSL launcher, which has no docker.
- `COMMANDS.md`: `curl -s localhost:8000/health` is now `curl.exe -s localhost:8000/health`. Curl is an alias of Invoke-WebRequest in PowerShell; use curl.exe.
