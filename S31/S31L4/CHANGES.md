# Changes to these exercise files

- `COMMANDS.md`: `curl -i -H "X-User: paddy" ... (every curl line)` is now `curl.exe -i -H "X-User: paddy" ...`. In Windows PowerShell 5.1 curl is an alias of Invoke-WebRequest, which rejects -i and -H.
- `COMMANDS.md`: `nginx -t -c "$PWD/nginx/nginx-lab.conf" -p "$PWD/nginx" (and the start, reload and stop lines)` is now `nginx -t -c nginx-lab.conf -p nginx/ (same -c and -p on start, -s reload and -s stop)`.
- `COMMANDS.md`: `nginx -c "$PWD/nginx/nginx-lab.conf" -p "$PWD/nginx"` is now `Start-Process nginx -ArgumentList '-c nginx-lab.conf -p nginx/' -WindowStyle Hidden`. Nginx for Windows stays in the foreground and would block the second terminal.
- `COMMANDS.md`: `for i in $(seq 1 40); do curl -s -o /dev/null -D - -H "X-User: user$i" ... | grep -i x-served-by; done | sort | uniq -c` is now `1..40 | % { curl.exe -s -o NUL -D - -H "X-User: user$_" "http://127.0.0.1:8100/api/invoices?customer=1000100" } | Select-String X-Served-By | Group-Object Line -NoElement`. Bash loop; PowerShell equivalent.
