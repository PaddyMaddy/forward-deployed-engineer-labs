# Diagnose a Broken Service: Logs, Ports, DNS and TLS: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Run a realistic incident drill: find four different faults layer by layer and write findings a customer would accept.

## What's inside
| Folder / file | What it is |
|---|---|
| `INCIDENT.md` | The drill: four faults to find |
| `triage.py` | First broken layer finder |
| `make_certs.py` | Lab certificates (from the lecture "Debugging DNS, Ports and TLS with curl, dig and openssl") |
| `tls_servers.py` | Lab HTTPS servers (from the lecture "Debugging DNS, Ports and TLS with curl, dig and openssl") |
| `scripts/` | Log summary (from the lecture "Permissions, Processes, Shell Scripts, Logs and SSH on Linux") |
| `data/` | Sample access log |
| `findings.md` | Template to fill in |
| `test_triage.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Permissions, Processes, Shell Scripts, Logs and SSH on Linux", "Debugging DNS, Ports and TLS with curl, dig and openssl"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Read `INCIDENT.md`.

## Steps (same order as the video)
1. Start the lab servers.
2. Find fault 1 (DNS), 2 (port), 3 (certificate) with `triage.py`.
3. Find fault 4 in the access log.
4. Fill in `findings.md`.
5. Run `pytest -q`.

## Expected output
```
FAIL layer=tls: certificate has expired
next: Check the certificate dates, the host names in subjectAltName and the CA chain (openssl s_client).
$ python triage.py https://localhost:8443/ --ca certs/ca.crt
OK   layer=http: HTTP 200 in 3 ms, certificate valid until Mar  1 03:23:30 2027 GMT
```

## Troubleshooting
- Every check fails at tcp -> tls_servers.py is not running
- dns check passes for .invalid -> Your DNS resolver answers every name (some ISPs do); use the hosts file to test instead

## Try it yourself
- Add a fifth fault: the server answers 503; extend triage.py to say 'application layer'.
- Make triage.py check a list of URLs from a file.

## What this lab covers
Run a realistic incident drill: find four different faults layer by layer and write findings a customer would accept.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start the lab
2. Find the faults (second terminal)
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
