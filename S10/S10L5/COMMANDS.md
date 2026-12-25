# A Webhook Consumer That Never Double-Processes: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
uv venv
uv pip install -r requirements.txt
python -c "import base64,os;print('whsec_'+base64.b64encode(os.urandom(32)).decode())"
$env:WEBHOOK_SECRET="<value>"; $env:SN_PASSWORD="<value>"
```

## 2. Terminal 1: mock ServiceNow

```bash
uvicorn mock_servicenow:app --port 8081
```

## 3. Terminal 2: consumer

```bash
uvicorn app.main:app --port 8000
```

## 4. Terminal 3: attack and process

```bash
python fire_duplicates.py --number INC0010002 --copies 20 --id msg_vpn_0001
python fire_duplicates.py --number INC0010004 --copies 5 --id msg_battery_0002
curl -s http://127.0.0.1:8000/admin/stats
$env:CRASH_AFTER_EFFECT='1'; $env:WORKER_NAME='worker-1'; python -m app.worker --drain  (then Remove-Item Env:CRASH_AFTER_EFFECT)
sleep 31
$env:WORKER_NAME='worker-2'; python -m app.worker --drain
curl.exe -s -u "paddy.admin:$env:SN_PASSWORD" "http://127.0.0.1:8081/api/now/table/incident?sysparm_query=number=INC0010002&sysparm_fields=number,work_notes"
curl -s http://127.0.0.1:8000/admin/events
```

## 5. Postman collection (needs Node.js)

```bash
npx newman run postman/consumer.postman_collection.json -e postman/local.postman_environment.json
```

## 6. Tests

```bash
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `sleep 31`: Start-Sleep 31. PowerShell has no sleep 31 shell command in this form.
- Instead of `curl -s http://127.0.0.1:8000/admin/stats (and /admin/events)`: `curl.exe -s ...`. In PowerShell curl is an alias of Invoke-WebRequest.
- Instead of `npx newman run postman/consumer.postman_collection.json -e postman/local.postman_environment.json`: npx newman run postman/consumer.postman_collection.json -e postman/local.postman_environment.json --env-var "webhook_secret=$env:WEBHOOK_SECRET". Fills in webhook_secret without editing the file or showing the secret.
