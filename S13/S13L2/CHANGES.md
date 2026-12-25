# Changes to these exercise files

- `COMMANDS.md`: `bash run-hardened.sh` is now `$env:MSYS_NO_PATHCONV=1; & "C:\Program Files\Git\bin\bash.exe" run-hardened.sh`. On Windows, bash is the WSL launcher, which has no docker.
- `COMMANDS.md`: `curl -s localhost:8000/health` is now `curl.exe -s localhost:8000/health`. Curl is an alias of Invoke-WebRequest in PowerShell; use curl.exe.
- `COMMANDS.md`: `docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd... < starter/Dockerfile` is now `Get-Content starter\Dockerfile | docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd60b7b7e3fbfc65e1383b9b5e25c9bfd7b8536de7a539fe68a12d`. PowerShell has no < input redirection; pipe the file in with Get-Content.
- `COMMANDS.md`: `docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd... < Dockerfile` is now `Get-Content Dockerfile | docker run --rm -i hadolint/hadolint:v2.15.1@sha256:32dac94127fd60b7b7e3fbfc65e1383b9b5e25c9bfd7b8536de7a539fe68a12d`. PowerShell has no < input redirection; pipe the file in with Get-Content.
- `COMMANDS.md`: corrected; the corrected file is in this folder. In PowerShell curl is Invoke-WebRequest and its quoting breaks JSON; use curl.exe and pipe the JSON body in.
- `COMMANDS.md`: corrected; the corrected file is in this folder. In PowerShell "$PWD:/work" is read as a drive-qualified variable; write ${PWD}.
