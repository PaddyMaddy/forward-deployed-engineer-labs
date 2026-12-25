"""A throwaway PostgreSQL server for the demos and tests of this section.

Order of preference:
1. DATABASE_URL is set            -> use that server (your own PostgreSQL, Docker, or a cloud database)
2. PostgreSQL binaries are found  -> start a temporary cluster: PG_BIN folder, the `embedded-postgres` wheel
                                     (pip install embedded-postgres: PostgreSQL 18 binaries, no admin rights), or initdb on PATH
3. none of these                  -> None (tests that need PostgreSQL are skipped)

Usage:
    with pgtemp.server() as url:          # url like postgresql://paddy@127.0.0.1:54331/postgres
        ...
    python pgtemp.py                      # start one and keep it running until Enter is pressed
"""
from __future__ import annotations

import contextlib
import importlib.util
import os
import shutil
import socket
import subprocess
import tempfile
from collections.abc import Iterator
from pathlib import Path


def find_bin() -> Path | None:
    if os.getenv("PG_BIN"):
        return Path(os.environ["PG_BIN"])
    spec = importlib.util.find_spec("embedded_postgres")      # located, not imported (its import needs a runtime dir)
    if spec and spec.submodule_search_locations:
        bindir = Path(next(iter(spec.submodule_search_locations))) / "pginstall" / "bin"
        if bindir.exists():
            return bindir
    initdb = shutil.which("initdb")
    return Path(initdb).parent if initdb else None


def free_port() -> int:
    lo, hi = (int(x) for x in os.getenv("PGTEMP_PORTS", "54330-54399").split("-"))
    for port in range(lo, hi + 1):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError(f"no free port in {lo}-{hi}")


@contextlib.contextmanager
def server(user: str = "paddy") -> Iterator[str | None]:
    if os.getenv("DATABASE_URL"):
        yield os.environ["DATABASE_URL"]
        return
    bindir = find_bin()
    if bindir is None:
        yield None
        return
    tmp = Path(tempfile.mkdtemp(prefix="pgtemp_"))
    data, port = tmp / "data", free_port()

    def run(tool: str, *args: str) -> None:
        subprocess.run([str(bindir / tool), *args], check=True, capture_output=True, text=True)

    def start(*args: str) -> None:
        subprocess.run([str(bindir / "pg_ctl"), *args], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        run("initdb", "-D", str(data), "-U", user, "--auth=trust", "--encoding=UTF8", "--locale=C")
        # not captured: on Windows the server keeps the output pipes open, and the call would never return
        start("-D", str(data), "-l", str(tmp / "server.txt"), "-w", "-o",
            f"-p {port} -k {tmp} -c listen_addresses=127.0.0.1 -c timezone=UTC -c shared_buffers=32MB -c max_wal_size=96MB -c min_wal_size=32MB", "start")
        yield f"postgresql://{user}@127.0.0.1:{port}/postgres"
    finally:
        subprocess.run([str(bindir / "pg_ctl"), "-D", str(data), "-m", "fast", "-w", "stop"], capture_output=True, check=False)
        shutil.rmtree(tmp, ignore_errors=True)


def psql_path() -> str:
    """The psql that belongs to the binaries found (or just 'psql' from PATH)."""
    bindir = find_bin()
    found = [bindir / n for n in ("psql", "psql.exe") if bindir and (bindir / n).exists()]
    return str(found[0]) if found else "psql"


if __name__ == "__main__":
    with server() as url:
        print(url or "No PostgreSQL found: set DATABASE_URL or `pip install embedded-postgres`.", flush=True)
        if url:
            print(f'In another terminal:  "{psql_path()}" "{url}"', flush=True)
        if url:
            input("PostgreSQL is running. Press Enter to stop it. ")
