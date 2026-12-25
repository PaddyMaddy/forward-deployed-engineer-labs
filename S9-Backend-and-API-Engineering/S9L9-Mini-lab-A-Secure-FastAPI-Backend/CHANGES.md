# Changes to these exercise files

- `COMMANDS.md`: `TOKEN=$(curl ... -d 'username=maddy&password=<sample password>' ...) (same for ADMIN with paddy)` is now `read -rsp 'Password: ' PW; then curl -d username=... --data-urlencode "password=$PW"; response printed with the access token masked`. Passwords and tokens must stay off screen.
