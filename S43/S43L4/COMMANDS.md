# VSAM-Style Data to PostgreSQL, Strangler Routing and Parallel Run: Commands

Every command shown in the video, in order. Run them inside the `final/` folder of these exercise files (`cd final`).
They are bash commands (Linux, macOS, or Ubuntu in WSL on Windows, as in the video).

## 0. Setup (once)

```bash
cd final
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cobc --version      # GnuCOBOL 3.x (Ubuntu / WSL: sudo apt install gnucobol3; macOS: brew install gnucobol)
sqlite3 --version   # only for the tamper step as shown in the video (Ubuntu / WSL: sudo apt install sqlite3)
```

No GnuCOBOL? Everything still runs: the router's legacy path and the parallel run use the recorded legacy output in tests/golden/.

## 1. Migrate and reconcile

```bash
python -m migration.copybook legacy/cpy/PMACCT.cpy
python tools/get_carddemo.py
python -m migration.copybook vendor/carddemo/app/cpy/CVACT01Y.cpy
python -m migration.load_sql --db out/cardops.db
python -m migration.reconcile --db out/cardops.db
```

## 2. Test the checks on a changed copy

As in the video (sqlite3 command line):

```bash
cp out/cardops.db out/tampered.db
sqlite3 out/tampered.db "UPDATE category_balance SET bal='1234.57' WHERE acct_id=101 AND cat_cd=1; DELETE FROM account WHERE acct_id=108"
python -m migration.reconcile --db out/tampered.db
```

Without the sqlite3 command line, the same change with Python:

```bash
cp out/cardops.db out/tampered.db
python - <<'PY'
import sqlite3
con = sqlite3.connect("out/tampered.db")
con.execute("UPDATE category_balance SET bal = '1234.57' WHERE acct_id = 101 AND CAST(bal AS REAL) = 1234.56")
con.execute("DELETE FROM account WHERE acct_id = 108")
con.commit()
print(con.total_changes, "rows changed")
PY
python -m migration.reconcile --db out/tampered.db
```

## 3. PostgreSQL (optional)

```bash
psql "$DATABASE_URL" -f migration/schema_postgres.sql
```

## 4. Router (two terminals)

Terminal 1:

```bash
uvicorn router.strangler:app --port 9962
```

Terminal 2 (shadow mode, account 101 on the allowlist):

```bash
for a in 101 103 105 108; do curl http://127.0.0.1:9962/accounts/$a/interest-preview; echo; done
curl -i http://127.0.0.1:9962/accounts/103/interest-preview      # shows the X-Served-By header
```

For the canary, change `mode: shadow` to `mode: canary` in `router/routing.yaml`, post to the reload endpoint and call every account (twice: each account takes the same path both times):

```bash
curl -X POST http://127.0.0.1:9962/admin/reload; echo
for a in {101..108}; do curl http://127.0.0.1:9962/accounts/$a/interest-preview; echo; done
```

To roll back, set `mode: legacy` and `allowlist: []`, then reload.

## 5. Parallel run and tests

```bash
python tools/parallel_run.py --date 2026-11-30
pytest -q      # 17 passed with GnuCOBOL; without it 16 passed, 1 skipped
```
