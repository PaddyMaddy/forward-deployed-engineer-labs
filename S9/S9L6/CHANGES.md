# Changes to these exercise files

- `COMMANDS.md`: `TOKEN=$(curl -s -X POST http://127.0.0.1:8000/v1/auth/token -d 'username=viewer&password=Viewer 2026 demo' | python -c ...)` is now `read -rsp 'Password: ' PW; then the same request with -d username=viewer --data-urlencode "password=$PW"`.
- `COMMANDS.md`: `(not in the file) POST /v1/admin/api-keys` is now `the response is piped through sed so the new API key prints as pmk_********`.
