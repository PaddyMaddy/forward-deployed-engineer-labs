# COBOL Program Structure, Copybooks and Batch vs CICS: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. GnuCOBOL (Ubuntu / WSL, once)

```bash
bash install_gnucobol.sh
```

## 2. Sample program

```bash
bash samples/run_sample.sh
```

## 3. CardDemo tour

```bash
python get_carddemo.py
python program_tour.py carddemo/app/cbl/CBACT01C.cbl carddemo/app/cbl/COACTVWC.cbl
```

## 4. Tests

```bash
pytest -q
```
