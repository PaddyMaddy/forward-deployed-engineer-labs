"""Create data/orders.db (SQLite) from data/orders.csv. Safe to run again."""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path

DATA = Path(__file__).parent / "data"


def create(db: Path = DATA / "orders.db") -> Path:
    db.unlink(missing_ok=True)
    with closing(sqlite3.connect(db)) as con, con, open(DATA / "orders.csv", newline="") as fh:
        con.execute("CREATE TABLE orders (order_id TEXT PRIMARY KEY, customer TEXT, status TEXT, amount_usd INTEGER, created_at TEXT)")
        con.executemany("INSERT INTO orders VALUES (:order_id, :customer, :status, :amount_usd, :created_at)", csv.DictReader(fh))
    return db


if __name__ == "__main__":
    print("created", create(), "with", sum(1 for _ in open(DATA / "orders.csv")) - 1, "orders")
