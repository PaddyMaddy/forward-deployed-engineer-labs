"""Golden master (characterization) for statement(): run many input combinations through the LEGACY code, store the
outputs, and compare every later version against them. Not 'what it should do': 'what it does today'.

The legacy code reads the system clock and prints. We do not edit it to record the master: a link seam replaces its
`datetime` module and stdout is captured. (The seamed copy in billing.py adds parameters for later, safer use.)

    python golden_master.py record           # once, from ../starter/billing.py -> golden/statement_master.json
    python golden_master.py check            # billing.py (seams added) against the master
    python golden_master.py check billing_v2 # the refactored version against the master
"""
from __future__ import annotations

import contextlib
import datetime
import importlib
import importlib.util
import io
import itertools
import json
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASTER = HERE / "golden" / "statement_master.json"
LEGACY = HERE.parent / "starter" / "billing.py"
DAYS = [datetime.date(2026, 11, 30), datetime.date(2026, 12, 15)]       # December changes the promo rate


def cases():
    for acct, bal, pay, (due, paid), promo, today in itertools.product(
            ["STD", "GOLD", "STAFF", "XYZ"], [0, 20, 999.99, 5000], [0, 20, 6000], [(10, 5), (10, 10), (10, 25)], [False, True], DAYS):
        yield {"acct_type": acct, "balance": bal, "payments": pay, "due_day": due, "paid_day": paid, "promo": promo, "today": today.isoformat()}


def legacy_fn(path: Path = LEGACY):
    spec = importlib.util.spec_from_file_location("legacy_billing", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    def call(today, out=None, **kw):
        class FixedDate(datetime.date):
            @classmethod
            def today(cls):
                return today
        mod.datetime = types.SimpleNamespace(date=FixedDate)            # link seam: swap the module the code uses
        with contextlib.redirect_stdout(io.StringIO()):
            return mod.statement(**kw)
    return call


def run_all(fn) -> dict[str, dict]:
    return {json.dumps(c, sort_keys=True): fn(**{**c, "today": datetime.date.fromisoformat(c["today"])}, out=lambda *a: None)
            for c in cases()}


def record(path: Path = MASTER, fn=None) -> int:
    data = run_all(fn or legacy_fn())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=0, sort_keys=True))
    return len(data)


def check(fn, path: Path = MASTER) -> list[tuple[str, dict, dict]]:
    expected = json.loads(path.read_text())
    actual = run_all(fn)
    return [(k, expected[k], actual.get(k)) for k in expected if expected[k] != actual.get(k)]


if __name__ == "__main__":
    if sys.argv[1:2] == ["record"]:
        print(f"recorded {record()} cases from the legacy code -> golden/{MASTER.name}")
    else:
        name = sys.argv[2] if len(sys.argv) > 2 else "billing"
        diffs = check(importlib.import_module(name).statement)
        print(f"{name}: {len(list(cases()))} cases, {len(diffs)} differences")
        for k, e, a in diffs[:3]:
            print(" ", k, "\n    expected", e, "\n    actual  ", a)
        sys.exit(1 if diffs else 0)
