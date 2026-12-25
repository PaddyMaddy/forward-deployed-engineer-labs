# Permissions, Processes, Shell Scripts, Logs and SSH on Linux: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Linux (WSL/VM), bash, SSH as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Use the Linux skills an FDE needs on a customer server: permissions, processes, services, log analysis and SSH.

## What's inside
| Folder / file | What it is |
|---|---|
| `scripts/` | Access log summary with awk |
| `data/` | Sample nginx access log (lab data) |
| `ssh/` | SSH config with a jump host |
| `test_scripts.py` | Tests that run the scripts |
| `requirements.txt` | Packages for the tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- WSL 2 Ubuntu or a Linux VM from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"

## Setup
1. Open an Ubuntu terminal (WSL 2 or a VM) in this folder.
2. Make the scripts executable: `chmod +x scripts/*.sh`.

## Steps (same order as the video)
1. Create the service user and folder (needs sudo).
2. Inspect processes and a systemd service.
3. Run `./scripts/log_summary.sh data/nginx-access-sample.txt`.
4. Run `./scripts/service_check.sh ...`.
5. Create an SSH key and use `ssh/config.example`.
6. Run `pytest -q`.

## Expected output
```
== Requests per status
      6 200
      1 201
      2 401
      2 502
      1 504
== Top 3 clients
      4 10.20.1.15
      3 10.20.1.31
      3 10.20.1.22
== 5xx by path (without query string)
      3 /api/search
== Slowest 3 requests (seconds)
60.000 GET /api/search?q=wifi 504
30.002 GET /api/search?q=printer 502
30.001 GET /api/search?q=payroll 502
== Error rate: 3/12
```

## Troubleshooting
- Permission denied when running a script -> `chmod +x scripts/*.sh`, or run it with `bash scripts/...`
- $'\r': command not found -> The file got Windows line endings: `sed -i 's/\r$//' scripts/*.sh`

## Try it yourself
- Add the p95 response time to log_summary.sh.
- Turn service_check.sh into a systemd timer that runs every minute.

## What this lab covers
Use the Linux skills an FDE needs on a customer server: permissions, processes, services, log analysis and SSH.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Users and permissions (lab VM)
2. Processes and services
3. Scripts
4. SSH
5. Windows line endings
6. Tests
7. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
