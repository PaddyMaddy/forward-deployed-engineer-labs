"""Permission-aware AI access, key rotation and audit in one run.

    python demo.py
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ai_access.retriever import Index, load
from audit.audit_log import AuditLog
from keys.api_keys import KeyStore

HERE = Path(__file__).parent
USERS = {"paddy": {"finance"}, "maddy": {"support"}}       # from the token's groups claim in production


def ask(index: Index, log: AuditLog, user: str, question: str) -> None:
    docs = index.search(question, USERS[user])
    log.write(user, "ai.ask", question=question, context_docs=[d.id for d in docs])
    print(f"{user:<6} asks {question!r}: context {[d.id for d in docs]}")


def main() -> None:
    index = Index(load(HERE / "data" / "documents.jsonl"))
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    log_path = out / "audit-trail.jsonl"
    log_path.unlink(missing_ok=True)
    log = AuditLog(log_path)

    print("== 1. The bug: retrieval without permissions")
    print("maddy  asks 'payroll salary': context", [d.id for d in index.search_no_acl("payroll salary")], "<- HR-201 leaks")
    print("== 2. Permission-aware retrieval")
    ask(index, log, "maddy", "payroll salary")
    ask(index, log, "paddy", "payroll salary")
    ask(index, log, "maddy", "vpn drops")

    print("== 3. API key rotation with a 24 h overlap")
    clock = {"now": datetime(2026, 11, 30, 9, 0, tzinfo=timezone.utc)}
    keys = KeyStore(now=lambda: clock["now"])
    old = keys.issue("reporting-job")
    print("issued key for reporting-job; stored as:", json.dumps({k: (v if k != 'digest' else v[:12] + '...') for k, v in vars(next(iter(keys.records.values()))).items() if k != 'expires'}))
    new = keys.rotate("reporting-job")
    log.write("paddy", "key.rotate", client="reporting-job")
    print("after rotate: old key ->", keys.verify(old), "| new key ->", keys.verify(new))
    clock["now"] += timedelta(hours=25)
    print("25 h later:   old key ->", keys.verify(old), "| new key ->", keys.verify(new))
    keys.revoke("reporting-job")
    log.write("paddy", "key.revoke", client="reporting-job")
    print("after revoke: new key ->", keys.verify(new))

    print("== 4. Tamper-evident audit trail")
    print("verify:", log.verify())
    lines = log_path.read_text().splitlines()
    rec = json.loads(lines[1])
    rec["context_docs"] = ["KB-102"]                     # someone edits history
    lines[1] = json.dumps(rec)
    log_path.write_text("\n".join(lines) + "\n")
    print("after editing line 2, verify:", log.verify())


if __name__ == "__main__":
    main()
