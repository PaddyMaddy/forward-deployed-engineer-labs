"""Create the service's feedback database (sample data) used in the backup and restore drill."""
import random
import sqlite3
import sys
from datetime import datetime, timedelta, timezone


def make(path: str, rows: int = 500) -> None:
    rng = random.Random(3)
    con = sqlite3.connect(path)
    con.executescript("""
        DROP TABLE IF EXISTS feedback;
        CREATE TABLE feedback (id INTEGER PRIMARY KEY, answer_id TEXT NOT NULL, rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                               comment TEXT, created_utc TEXT NOT NULL);
    """)
    start = datetime(2026, 11, 1, tzinfo=timezone.utc)
    con.executemany("INSERT INTO feedback (answer_id, rating, comment, created_utc) VALUES (?, ?, ?, ?)",
                    [(f"ANS-{i:05d}", rng.choice([5, 5, 4, 4, 3, 2, 1]), rng.choice(["", "helpful", "wrong article", "too slow"]),
                      (start + timedelta(minutes=37 * i)).isoformat()) for i in range(rows)])
    con.commit(); con.close()


if __name__ == "__main__":
    make(sys.argv[1] if len(sys.argv) > 1 else "app.db")
    print("created app.db with 500 feedback rows (sample data)")
