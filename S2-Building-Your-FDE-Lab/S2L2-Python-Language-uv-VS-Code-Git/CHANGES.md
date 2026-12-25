# Changes to these exercise files

- `exercise/check_toolchain.py`: `if shutil.which(cmd[0]) is None and cmd[0] != sys.executable: return None ... subprocess.run(cmd, ...)` is now `exe = cmd[0] if cmd[0] == sys.executable else shutil.which(cmd[0]); if exe is None: return None; subprocess.run([exe, *cmd[1:]], ...)`. On Windows npm and code are .cmd files; running the bare name fails, so npm showed MISSING and the check exited 1 although npm 11.21.3 was installed.
- `exercise/ (new file pyproject.toml)`: `uv run pytest -q  (with only requirements.txt)` is now `uv run pytest -q  (with pyproject.toml listing pytest>=9.0)`.
