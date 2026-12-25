#!/usr/bin/env bash
# Compile and run the legacy INTCALC batch with GnuCOBOL, the way the JCL step would run it.
#   bash tools/run_legacy.sh 2026-11-30 out/legacy
# Needs GnuCOBOL 3.2 (cobc on PATH). DD_<name> variables play the role of JCL DD statements.
set -euo pipefail
RUN_DATE="${1:-2026-11-30}"; OUT="${2:-out/legacy}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/$OUT" "$ROOT/build"
cobc -x -fsign=EBCDIC -I "$ROOT/legacy/cpy" -o "$ROOT/build/INTCALC" "$ROOT/legacy/cbl/INTCALC.cbl"
export DD_TCATBAL="$ROOT/legacy/data/TCATBAL.dat" DD_DISCGRP="$ROOT/legacy/data/DISCGRP.dat" DD_ACCTIN="$ROOT/legacy/data/ACCTDATA.dat"
export DD_ACCTOUT="$ROOT/$OUT/ACCTOUT.dat" DD_TRANOUT="$ROOT/$OUT/TRANOUT.dat"
"$ROOT/build/INTCALC" "$RUN_DATE" | tee "$ROOT/$OUT/SYSOUT.txt"
