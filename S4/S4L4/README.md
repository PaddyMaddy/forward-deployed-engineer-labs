# Debugging DNS, Ports and TLS with curl, dig and openssl: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Debug a connection layer by layer and read the three TLS errors you will meet most often.

## What's inside
| Folder / file | What it is |
|---|---|
| `diagnose.sh` | Layer-by-layer diagnosis |
| `make_certs.py` | Lab CA + good / expired / wrong-host certificates |
| `tls_servers.py` | Three local HTTPS servers |
| `test_tls_lab.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Permissions, Processes, Shell Scripts, Logs and SSH on Linux"

## Setup
1. Ubuntu terminal (WSL 2 or VM) with `sudo apt install -y dnsutils netcat-openbsd curl openssl`.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run the public checks against example.com.
2. Create the lab certificates: `python make_certs.py`.
3. Start the servers: `python tls_servers.py`.
4. In a second terminal call ports 8443, 8444, 8445 with curl.
5. Run `./diagnose.sh` against a good, an expired and a closed port.
6. Run `pytest -q`.

## Expected output
```
$ curl --cacert certs/ca.crt https://localhost:8444/
curl: (60) SSL certificate problem: certificate has expired
$ curl --cacert certs/ca.crt https://localhost:8445/
curl: (60) SSL: no alternative certificate subject name matches target host name 'localhost'
$ ./diagnose.sh localhost 8499; echo $?
1) DNS
   localhost needs no DNS lookup
2) TCP port 8499
   FAIL: cannot connect to localhost:8499 (service down, wrong port, firewall or security group)
2
```

## Troubleshooting
- dig: command not found -> `sudo apt install dnsutils`
- Address already in use -> Another tls_servers.py is still running: stop it with Ctrl+C

## Try it yourself
- Add a check that warns when a certificate expires in less than 14 days.
- Point diagnose.sh at your company's public website.

## What this lab covers
Debug a connection layer by layer and read the three TLS errors you will meet most often.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Public checks
2. Lab PKI and servers
3. Break it (second terminal)

See `CHANGES.md` for what was corrected compared with the first version of these files.

## Before you start

`diagnose.sh` is a bash script that uses `nc` (netcat) and `dig`, so run it on Linux, macOS or WSL with those two tools installed. On plain Windows PowerShell it will not run; the Python tests and the other steps work everywhere.
