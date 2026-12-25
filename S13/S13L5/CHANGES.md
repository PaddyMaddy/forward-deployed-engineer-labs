# Changes to these exercise files

- `COMMANDS.md`: `uv export --no-dev --no-hashes --format requirements.txt > requirements.lock.txt` is now `uv export --no-dev --no-hashes --format requirements.txt -o requirements.lock.txt`. PowerShell 5.1 '>' writes UTF-16.
- `COMMANDS.md`: `git add . && git commit -m "ci: build, test, scan, deploy"` is now `git add . ; git commit -m "ci: build, test, scan, deploy"`.
- `COMMANDS.md`: `docker run ... -v "$PWD:/repo"` is now `-v "${PWD}:/repo"`. PowerShell parses $PWD: as a scoped variable.
