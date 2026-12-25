#!/usr/bin/env bash
# Layer by layer: DNS -> TCP port -> TLS certificate -> HTTP. Stops at the first broken layer.
# Usage: ./diagnose.sh <host> [port] [path] [ca-file]
set -uo pipefail
HOST="${1:?host}"; PORT="${2:-443}"; URLPATH="${3:-/}"; CA="${4:-}"
CAOPT=(); [ -n "$CA" ] && CAOPT=(--cacert "$CA")

echo "1) DNS"
if [[ "$HOST" =~ ^[0-9.]+$ || "$HOST" == "localhost" ]]; then echo "   $HOST needs no DNS lookup"
else
  ADDRS=$(dig +short "$HOST" A; dig +short "$HOST" AAAA)
  [ -z "$ADDRS" ] && { echo "   FAIL: $HOST does not resolve (check the name, the DNS record, /etc/hosts)"; exit 1; }
  echo "$ADDRS" | sed 's/^/   /'
fi

echo "2) TCP port $PORT"
if nc -z -w 3 "$HOST" "$PORT" 2>/dev/null; then echo "   open"
else echo "   FAIL: cannot connect to $HOST:$PORT (service down, wrong port, firewall or security group)"; exit 2; fi

echo "3) TLS"
CERT=$(echo | openssl s_client -connect "$HOST:$PORT" -servername "$HOST" ${CA:+-CAfile "$CA"} 2>/dev/null | openssl x509 -noout -subject -enddate -ext subjectAltName 2>/dev/null)
if [ -z "$CERT" ]; then echo "   no TLS on this port (plain HTTP?)"; SCHEME=http
else echo "$CERT" | sed 's/^/   /'; SCHEME=https; fi

echo "4) HTTP"
ERRFILE=$(mktemp)
OUT=$(curl -sS -o /dev/null "${CAOPT[@]}" --max-time 10 \
  -w 'status=%{http_code} dns=%{time_namelookup}s connect=%{time_connect}s tls=%{time_appconnect}s first_byte=%{time_starttransfer}s total=%{time_total}s' \
  "$SCHEME://$HOST:$PORT$URLPATH" 2>"$ERRFILE")
RC=$?
echo "   $OUT"
if [ $RC -ne 0 ]; then echo "   FAIL at TLS/HTTP: $(head -1 "$ERRFILE")"; rm -f "$ERRFILE"; exit 3; fi
rm -f "$ERRFILE"
exit 0
