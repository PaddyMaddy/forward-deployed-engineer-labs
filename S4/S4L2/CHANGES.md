# Changes to these exercise files

- `COMMANDS.md`: `./scripts/service_check.sh uvicorn 8000 http://127.0.0.1:8000/health` is now `./scripts/service_check.sh uvicorn 8000 http://127.0.0.1:8000/health; echo $?`. The video says the exit code is one, so it has to be shown.
- `COMMANDS.md`: `ssh-copy-id -i ~/.ssh/id_ed25519_lab.pub paddy@<lab-ip>` is now `(not run)`. There is no second server to copy the key to, and the video does not narrate this command.
- `COMMANDS.md`: now has `cp -n ssh/config.example ~/.ssh/config`. The video copies the config blocks; the command is not listed.
