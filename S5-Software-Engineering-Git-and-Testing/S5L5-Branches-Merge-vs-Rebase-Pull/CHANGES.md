# Changes to these exercise files

- `test_git_lab.py`: `subprocess.run(["bash", "git_lab.sh"], ...)` is now `subprocess.run([shutil.which("bash"), "git_lab.sh"], ...)`. On Windows, Python finds the WSL bash.exe in System32 before Git Bash, and the test fails with exit status 1.
- `README.md, COMMANDS.md`: `bash git_lab.sh` is now `bash git_lab.sh (Git Bash first on PATH)`. On Windows `bash` can resolve to WSL, which fails without a Linux distro.
