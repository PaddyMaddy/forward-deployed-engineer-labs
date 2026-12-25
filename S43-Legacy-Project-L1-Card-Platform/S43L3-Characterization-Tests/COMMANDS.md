# Characterization Tests and Rebuilding One Capability as a Service: Commands

Every command shown in the video, in order. Run them inside the `final/` folder of these exercise files (`cd final`).
The commands are bash commands (Linux, macOS, or Ubuntu in WSL on Windows, as in the video).

## 0. Setup (once)

```bash
cd final
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cobc --version        # GnuCOBOL 3.x; Ubuntu / WSL: sudo apt install gnucobol3, macOS: brew install gnucobol
```

Windows without WSL: `.venv\Scripts\activate` in PowerShell, skip step 1 (it needs bash and GnuCOBOL) and compare against the recorded legacy output in `tests/golden`. In Windows PowerShell 5.1 type `curl.exe` instead of `curl`.

## 1. Legacy run (needs GnuCOBOL)

```bash
bash tools/run_legacy.sh 2026-11-30 out/legacy
mkdir -p tests/golden
cp out/legacy/* tests/golden/
```

The copy makes the golden master: `TRANOUT.dat`, `ACCTOUT.dat` and `SYSOUT.txt`. Golden files come only from the legacy batch, never from the new code.

## 2. New service

```bash
python -m service.interest --out out/python
python tools/compare_outputs.py out/legacy out/python
python tools/compare_outputs.py tests/golden out/python
```

`--date 2026-11-30` is the default run date. Break it on purpose: in `service/interest.py` replace `ROUND_DOWN` with `ROUND_HALF_UP` (both places: the import and the quantize), run the two commands again, then put `ROUND_DOWN` back.

## 3. API

Terminal 1 (keeps running):

```bash
uvicorn service.api:app --port 9961
```

Terminal 2 (with the same venv active):

```bash
curl -s http://127.0.0.1:9961/accounts/101/interest-preview | python -m json.tool
```

Stop the server with Ctrl+C in terminal 1.

## 4. Tests

```bash
pytest -q
```

10 passed with GnuCOBOL installed; without it, 9 passed and 1 skipped (the test that compiles and runs the COBOL batch).
