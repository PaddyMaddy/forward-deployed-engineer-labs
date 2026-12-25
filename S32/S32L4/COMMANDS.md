# Run and Document One CardDemo Batch Program End to End: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Once

```bash
bash install_gnucobol.sh
python get_carddemo.py
```

## 2. Everything in order

```bash
bash lab.sh
```

## 3. Step by step

```bash
bash build.sh
python setup_data.py
python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl
DD_ACCTFILE=work/ACCTDATA.ksds DD_OUTFILE=work/ACCTDATA.before_intcalc.txt bin/LOADKSDS UACC
DD_TCATBALF=work/TCATBALF.ksds DD_OUTFILE=work/TCATBALF.before_intcalc.txt bin/LOADKSDS UTCB
python run_jcl.py carddemo/app/jcl/INTCALC.jcl
DD_ACCTFILE=work/ACCTDATA.ksds DD_OUTFILE=work/ACCTDATA.after_intcalc.txt bin/LOADKSDS UACC
python verify_interest.py
python document_run.py
```

## 4. Tests

```bash
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `python get_carddemo.py (every python ... line, inside Ubuntu 24.04)`: same, after sudo apt-get install -y python-is-python3 (or type python3). Ubuntu 24.04 has no python command, only python3; the README says to run everything inside WSL.
