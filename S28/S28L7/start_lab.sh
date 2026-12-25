#!/usr/bin/env bash
# Start the four local systems for the mini-lab (Ctrl+C stops all). Ports: 8081-8083 mocks, 8085 legacy SOAP.
set -euo pipefail
cd "$(dirname "$0")"
python run_mocks.py & MOCKS=$!
python legacy/soap_server.py --port 8085 & SOAP=$!
trap 'kill $MOCKS $SOAP 2>/dev/null' EXIT
wait
