# A Webhook Receiver with Idempotency Keys, Backoff and a DLQ: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
uv venv
uv pip install -r requirements.txt
python -c "import base64,os;print('whsec_'+base64.b64encode(os.urandom(32)).decode())"
export WEBHOOK_SECRET=<the value printed above>   # PowerShell: $env:WEBHOOK_SECRET="..."
```

## 2. Redis (optional, needs Docker)

```bash
docker run -d --name redis -p 6379:6379 redis:8
```

## 3. Run the receiver (terminal 1)

```bash
$env:REDIS_URL='memory://'; $env:INLINE_WORKER='1'; uvicorn app.main:app --port 8000
# with a real Redis: uvicorn app.main:app --port 8000   and in another terminal: python -m app.worker
```

## 4. Send events (terminal 2)

```bash
python send_event.py --number INC0010101
python send_event.py --number INC0010102 --times 3
curl.exe -s -X POST http://127.0.0.1:8000/webhooks/servicenow -H "webhook-id: msg_fake" -H "webhook-timestamp: $([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())" -H "webhook-signature: v1,AAAA" -d "{}"
python send_event.py --number INC0010103 --simulate flaky
python send_event.py --number INC0010104 --simulate down --id msg_down_demo
curl -s http://127.0.0.1:8000/admin/stats
curl -s http://127.0.0.1:8000/admin/dlq
curl -s -X POST http://127.0.0.1:8000/admin/dlq/msg_down_demo/replay
```

## 5. SQS

```bash
python sqs_demo.py
python sqs_demo.py --aws   # real AWS account, creates two queues
```

## 6. Tests

```bash
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `curl -s http://127.0.0.1:8000/admin/stats (and /admin/dlq, POST replay)`: `curl.exe -s ...`. Use curl.exe in PowerShell.
- Instead of `export WEBHOOK_SECRET=<value>`: `$env:WEBHOOK_SECRET="<value>"`.
