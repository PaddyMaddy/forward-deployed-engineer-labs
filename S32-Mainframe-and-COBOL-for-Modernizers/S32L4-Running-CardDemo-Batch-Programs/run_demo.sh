#!/usr/bin/env bash
# The whole demo in order (after install_gnucobol.sh and python get_carddemo.py)
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
python setup_data.py
python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl || true      # MAXCC=0004 is expected: some transactions are rejected
python trace_data.py
python trace_run.py 3
