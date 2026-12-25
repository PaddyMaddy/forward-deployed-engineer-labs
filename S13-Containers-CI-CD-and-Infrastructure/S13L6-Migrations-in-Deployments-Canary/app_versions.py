"""Three app versions' data access, to show why expand / contract lets old and new code run side by side."""
from __future__ import annotations

from sqlalchemy import text


class V1:
    def add(self, conn, number, desc):
        conn.execute(text("INSERT INTO tickets (number, short_desc) VALUES (:n, :d)"), {"n": number, "d": desc})

    def read(self, conn, number):
        return conn.execute(text("SELECT short_desc FROM tickets WHERE number=:n"), {"n": number}).scalar_one()


class V2:                                    # during the canary: writes both columns, reads the new one with a fallback
    def add(self, conn, number, desc):
        conn.execute(text("INSERT INTO tickets (number, short_desc, summary) VALUES (:n, :d, :d)"), {"n": number, "d": desc})

    def read(self, conn, number):
        return conn.execute(text("SELECT COALESCE(summary, short_desc) FROM tickets WHERE number=:n"), {"n": number}).scalar_one()


class V3:                                    # after the contract step: new column only
    def add(self, conn, number, desc):
        conn.execute(text("INSERT INTO tickets (number, summary) VALUES (:n, :d)"), {"n": number, "d": desc})

    def read(self, conn, number):
        return conn.execute(text("SELECT summary FROM tickets WHERE number=:n"), {"n": number}).scalar_one()
