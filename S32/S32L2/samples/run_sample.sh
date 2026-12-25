#!/usr/bin/env bash
# Compile and run the sample batch program with GnuCOBOL. ACCTIN is the DD name: GnuCOBOL reads it from DD_ACCTIN.
set -uo pipefail
cd "$(dirname "$0")"
cobc -x -I . PMSTMT1B.cbl -o pmstmt1b || exit 1
DD_ACCTIN=accounts.dat ./pmstmt1b
echo "RETURN CODE: $?"
