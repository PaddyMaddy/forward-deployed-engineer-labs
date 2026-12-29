#!/usr/bin/env bash
# Compile the helpers and the CardDemo batch programs used in this section into ./bin
#   -std=ibm        IBM Enterprise COBOL dialect
#   -fsign=EBCDIC   signed DISPLAY numbers use the mainframe overpunch ({ A-I } J-R), as in CardDemo's ASCII data
#   -ftrace         (traced copy of CBTRN02C) writes every paragraph entered to COB_TRACE_FILE when COB_SET_TRACE=Y
set -euo pipefail
cd "$(dirname "$0")"
CD=carddemo/app
mkdir -p bin
cobc -x -o bin/LOADKSDS cobol/LOADKSDS.cbl
cobc -x -o bin/RUNPARM  cobol/RUNPARM.cbl
cobc -m -o bin/CEE3ABD.so cobol/CEE3ABD.cbl
cobc -x -std=ibm -fsign=EBCDIC -I $CD/cpy -o bin/CBTRN02C   $CD/cbl/CBTRN02C.cbl
cobc -x -std=ibm -fsign=EBCDIC -I $CD/cpy -ftrace -o bin/CBTRN02C_TRACE $CD/cbl/CBTRN02C.cbl
cobc -m -std=ibm -fsign=EBCDIC -I $CD/cpy -o bin/CBACT04C.so $CD/cbl/CBACT04C.cbl
ls bin
