# Diagnose and Recover a Failing AI System: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files. They work the same in Windows PowerShell.

## 1. Diagnose

```bash
cd starter
python doctor.py
```

## 2. Recover

```bash
python restore_index.py
python doctor.py --requests 40
python doctor.py
```

Between the runs, edit `starter/service.env` one setting at a time (see the README). With `RETRIES=1` the error rate is not the same on every run: the fake model's seeded random numbers are shared by 16 parallel requests, so most runs show 1.7% errors and some show 0.0%. That is the lab's point: sixty requests can't tell the two fixes apart.

## 3. Prove (two terminals, both in the final folder)

First terminal (it is still in `starter`):

```bash
cd ../final
python run_service.py --port 9951
```

Second terminal (a new terminal opens in the top folder):

```bash
cd final
k6 run k6/smoke.js
```

## 4. Compare and test

In the second terminal (already in `final`):

```bash
pytest -q
```
