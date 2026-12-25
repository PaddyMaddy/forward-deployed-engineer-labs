#!/usr/bin/env bash
# Summarize an nginx-style access log: requests per status, top clients, 5xx paths, slowest requests.
# Usage: ./log_summary.sh data/nginx-access-sample.txt
set -euo pipefail
LOG="${1:?usage: $0 <access.log>}"
[ -r "$LOG" ] || { echo "cannot read $LOG" >&2; exit 2; }

echo "== Requests per status"
awk '{print $9}' "$LOG" | sort | uniq -c | sort -k2n

echo "== Top 3 clients"
awk '{print $1}' "$LOG" | sort | uniq -c | sort -rn | head -3

echo "== 5xx by path (without query string)"
awk '$9 ~ /^5/ {split($7, p, "?"); print p[1]}' "$LOG" | sort | uniq -c | sort -rn

echo "== 5xx by client"
awk '$9 ~ /^5/ {print $9, $1}' "$LOG" | sort | uniq -c

echo "== Slowest 3 requests (seconds)"
awk '{print $NF, $6, $7, $9}' "$LOG" | tr -d '"' | sort -rn | head -3

ERRORS=$(awk '$9 ~ /^5/' "$LOG" | wc -l)
TOTAL=$(wc -l < "$LOG")
echo "== Error rate: $ERRORS/$TOTAL"
if [ "$ERRORS" -gt 0 ]; then exit 1; fi
