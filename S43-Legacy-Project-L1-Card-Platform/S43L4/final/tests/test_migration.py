import sqlite3
from decimal import Decimal as D
from pathlib import Path

from migration.copybook import layout, unpack_comp3
from migration.load_sql import load
from migration.reconcile import ok, reconcile
from service.records import LAYOUTS

ROOT = Path(__file__).resolve().parents[1]


def test_copybook_layouts_match_the_hand_written_ones():
    for cpy, name in [("PMTCBAL", "TCATBAL"), ("PMDISGRP", "DISCGRP"), ("PMACCT", "ACCOUNT"), ("PMTRAN", "TRAN")]:
        got = [(f["length"], f["kind"], f["scale"]) for f in layout((ROOT / "legacy/cpy" / f"{cpy}.cpy").read_text())]
        want = [(l, "S" if k == "S" else k, s) for _, l, k, s in LAYOUTS[name]]
        assert got == want, cpy


def test_packed_decimal():
    assert unpack_comp3(bytes.fromhex("0012345C"), 2) == D("123.45")
    assert unpack_comp3(bytes.fromhex("0000134D"), 2) == D("-1.34")


def test_load_and_reconcile_then_catch_tampering(tmp_path):
    db = str(tmp_path / "cardops.db")
    assert load(db) == {"account": 8, "category_balance": 12, "disclosure_group": 11}
    assert all(ok(r) for r in reconcile(db))
    con = sqlite3.connect(db)
    con.execute("UPDATE category_balance SET bal='1234.65' WHERE acct_id=101 AND cat_cd=1")
    con.execute("DELETE FROM account WHERE acct_id=108")
    con.commit()
    rep = {r["table"]: r for r in reconcile(db)}
    assert rep["account"]["missing"] == [("108",)] and rep["category_balance"]["changed"] == [("101", "01", "1")]
    assert rep["category_balance"]["target_total"] - rep["category_balance"]["source_total"] == D("0.09")
