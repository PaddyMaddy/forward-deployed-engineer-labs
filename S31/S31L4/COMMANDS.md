# Strangler Routing with an Anti-Corruption Layer: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
On Windows PowerShell, type `curl.exe` (plain `curl` there is a different command). On macOS / Linux, `curl` is fine.

## 1. Run

```bash
python run_all.py
```

## 2. Try it (second terminal)

```bash
curl.exe -i -H "X-User: paddy" "http://127.0.0.1:8100/api/invoices?customer=1000100"
curl.exe -i -H "X-User: maddy" "http://127.0.0.1:8100/api/invoices?customer=1000100"
curl.exe http://127.0.0.1:8100/v2/customers/1000100/invoices
curl.exe http://127.0.0.1:8100/_routes
```

After a change in config/routes.json, stop `run_all.py` with Ctrl+C and start it again: the gateway reads the file at startup.

## 3. nginx instead of gateway.py (optional)

Install nginx first (Windows: the zip from nginx.org, folder added to PATH; macOS / Linux: your package manager).
The `nginx` folder has empty `logs` and `temp` folders, which nginx for Windows needs.

Stop `run_all.py` with Ctrl+C, then start only the two services in the first terminal:

```bash
python run_all.py --no-gateway
```

In the second terminal (`-p` is the nginx folder; `-c` is read from inside it):

Windows PowerShell:

```powershell
nginx -t -c nginx-lab.conf -p nginx/
Start-Process nginx -ArgumentList '-c nginx-lab.conf -p nginx/' -WindowStyle Hidden
curl.exe -i -H "X-User: paddy" "http://127.0.0.1:8100/api/invoices?customer=1000100"
# uncomment the canary line in nginx/strangler.conf, set it to 50%, then:
nginx -s reload -c nginx-lab.conf -p nginx/
1..40 | % { curl.exe -s -o NUL -D - -H "X-User: user$_" "http://127.0.0.1:8100/api/invoices?customer=1000100" } | Select-String X-Served-By | Group-Object Line -NoElement
nginx -s stop -c nginx-lab.conf -p nginx/
```

macOS / Linux:

```bash
nginx -t -c nginx-lab.conf -p nginx/
nginx -c nginx-lab.conf -p nginx/
curl -i -H "X-User: paddy" "http://127.0.0.1:8100/api/invoices?customer=1000100"
# uncomment the canary line in nginx/strangler.conf, set it to 50%, then:
nginx -s reload -c nginx-lab.conf -p nginx/
for i in $(seq 1 40); do curl -s -o /dev/null -D - -H "X-User: user$i" "http://127.0.0.1:8100/api/invoices?customer=1000100" | grep -i x-served-by; done | sort | uniq -c
nginx -s stop -c nginx-lab.conf -p nginx/
```

## 4. Tests

```bash
pytest -q
```
