# Changes to these exercise files

- `COMMANDS.md`: `curl -s localhost:8000/health` is now `curl -s localhost:8000/health; echo $?`. Curl -s prints nothing when the port is closed; the exit code 7 shows on screen that the app is not reachable directly.
