# Changes to these exercise files

- `COMMANDS.md`: `curl -s localhost:8000/health` is now `curl.exe -s localhost:8000/health`. In PowerShell curl is Invoke-WebRequest; curl.exe is the real curl.
- `COMMANDS.md`: corrected; the corrected file is in this folder. PowerShell reads $PWD:/repo as a drive-qualified variable; ${PWD} is needed.
- `COMMANDS.md`: `python3 -c "import urllib.parse; print(urllib.parse.quote(..., safe=''))"` is now `python -c "import urllib.parse; print(urllib.parse.quote('ghcr.io/paddymaddy/summary-api:sha-3f2a9c1', safe=''))"`. Python3 does not exist on Windows (it is a Store shortcut); python runs the same code.
