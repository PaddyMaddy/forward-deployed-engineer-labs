# Diagnose a Broken Service: Logs, Ports, DNS and TLS: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start the lab

```bash
pip install -r requirements.txt
python make_certs.py
python tls_servers.py
```

## 2. Find the faults (second terminal)

```bash
python triage.py https://tickets.paddymaddy.invalid/health
python triage.py https://localhost:8450/
python triage.py https://localhost:8444/ --ca certs/ca.crt
python triage.py https://localhost:8445/ --ca certs/ca.crt
bash scripts/log_summary.sh data/nginx-access-sample.txt
python triage.py https://localhost:8443/ --ca certs/ca.crt
```

## 3. Tests

```bash
pytest -q
```
