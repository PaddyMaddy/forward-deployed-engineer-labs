# Changes to these exercise files

- `COMMANDS.md`: `bash upgrade_and_prove.sh` is now `bash upgrade_and_prove.sh in Git Bash (in Windows PowerShell: & "C:\Program Files\Git\bin\bash.exe" upgrade_and_prove.sh); the video types bash with Git\bin first on PATH`. In Windows PowerShell, bash is the WSL launcher, and WSL has no JDK 21 or Maven.
- `upgrade_and_prove.sh`: corrected; the corrected file is in this folder.
- `golden_http.py`: `print(f"... -> {GOLDEN}") and print(f"... against {GOLDEN}: ...")` is now `{GOLDEN.as_posix()} in both lines`.
