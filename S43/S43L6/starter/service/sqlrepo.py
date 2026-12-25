"""SQL repository for the interest service (after the data migration).

SQLite file path in this lab; in production the same queries run on PostgreSQL through psycopg (DB URL in CARDOPS_DB).
"""
from __future__ import annotations

import sqlite3
from decimal import Decimal


class SqlRepo:
    def __init__(self, db: str):
        if db.startswith("postgresql://"):
            import psycopg                      # pip install "psycopg[binary]"; not needed for the SQLite lab
            self.con, self.ph = psycopg.connect(db), "%s"
        else:
            self.con, self.ph = sqlite3.connect(db), "?"

    def _q(self, sql: str, args: tuple = ()) -> list[dict]:
        cur = self.con.cursor()
        cur.execute(sql.replace("?", self.ph), args)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

    @staticmethod
    def _money(r: dict, *cols: str) -> dict:
        for c in cols:
            r[c] = Decimal(str(r[c])).quantize(Decimal("0.01"))
        return r

    def accounts(self) -> list[dict]:
        return [self._money(r, "curr_bal", "credit_limit", "cyc_credit", "cyc_debit") for r in self._q("SELECT * FROM account ORDER BY acct_id")]

    def account(self, acct_id: int) -> dict | None:
        r = self._q("SELECT * FROM account WHERE acct_id = ?", (acct_id,))
        return self._money(r[0], "curr_bal", "credit_limit", "cyc_credit", "cyc_debit") if r else None

    def balances(self, acct_id: int | None = None) -> list[dict]:
        sql = "SELECT acct_id, type_cd, cat_cd, bal FROM category_balance" + (" WHERE acct_id = ?" if acct_id is not None else "")
        return [self._money(r, "bal") for r in self._q(sql + " ORDER BY acct_id, type_cd, cat_cd", (acct_id,) if acct_id is not None else ())]

    def disclosure(self) -> list[dict]:
        return [self._money(r, "int_rate") for r in self._q("SELECT * FROM disclosure_group")]
