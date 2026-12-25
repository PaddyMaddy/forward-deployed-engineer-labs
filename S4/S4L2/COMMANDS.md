# Permissions, Processes, Shell Scripts, Logs and SSH on Linux: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Users and permissions (lab VM)

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin svc-tickets
sudo mkdir -p /opt/tickets
sudo chown svc-tickets: /opt/tickets
sudo chmod 750 /opt/tickets
ls -ld /opt/tickets
```

## 2. Processes and services

```bash
ps -eo pid,user,%cpu,%mem,cmd --sort=-%cpu | head
systemctl status nginx
journalctl -u nginx --since "10 min ago"
```

## 3. Scripts

```bash
chmod +x scripts/*.sh
./scripts/log_summary.sh data/nginx-access-sample.txt; echo $?
./scripts/service_check.sh uvicorn 8000 http://127.0.0.1:8000/health; echo $?
```

## 4. SSH

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_lab -C paddy@paddymaddy.com
ssh-copy-id -i ~/.ssh/id_ed25519_lab.pub paddy@<lab-ip>
ssh paddymaddy-app
```

## 5. Windows line endings

```bash
printf '#!/usr/bin/env bash\r\n\r\necho ready\r\n' > from_windows.sh
bash from_windows.sh
sed -i 's/\r$//' from_windows.sh
bash from_windows.sh
```

## 6. Tests

```bash
pip install -r requirements.txt
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `ssh-copy-id -i ~/.ssh/id_ed25519_lab.pub paddy@<lab-ip>`: (not run). There is no second server to copy the key to, and the video does not narrate this command.
- Add this step: `cp -n ssh/config.example ~/.ssh/config`. The video copies the config blocks; the command is not listed.
