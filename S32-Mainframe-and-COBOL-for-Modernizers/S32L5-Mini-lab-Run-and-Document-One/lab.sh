#!/usr/bin/env bash
# Mini-lab: run INTCALC (CBACT04C) end to end after the nightly posting, verify it, document it.
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
python setup_data.py
python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl || true                 # MAXCC=0004 expected (rejects)
echo "== snapshot before INTCALC"
DD_ACCTFILE=work/ACCTDATA.ksds DD_OUTFILE=work/ACCTDATA.before_intcalc.txt bin/LOADKSDS UACC
DD_TCATBALF=work/TCATBALF.ksds DD_OUTFILE=work/TCATBALF.before_intcalc.txt bin/LOADKSDS UTCB
python run_jcl.py carddemo/app/jcl/INTCALC.jcl
DD_ACCTFILE=work/ACCTDATA.ksds DD_OUTFILE=work/ACCTDATA.after_intcalc.txt bin/LOADKSDS UACC
python document_run.py
