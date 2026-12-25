#!/usr/bin/env bash
# Create the database password file used as a Compose secret (never commit it).
# Compose mounts a file secret with the file's own permissions, so the non-root app user (uid 10001) must be able to
# read it: the file is 644 and the secrets/ folder is 700, so other users on this machine still cannot reach it.
set -euo pipefail
mkdir -p secrets
chmod 700 secrets
python -c "import secrets; print(secrets.token_urlsafe(24))" > secrets/db_password.txt
chmod 644 secrets/db_password.txt
echo "secrets/db_password.txt created"
