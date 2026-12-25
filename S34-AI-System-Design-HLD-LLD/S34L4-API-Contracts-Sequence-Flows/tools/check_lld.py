"""check_lld.py: keep the LLD artefacts consistent with each other.

1. The OpenAPI file is valid (openapi-spec-validator, OpenAPI 3.2).
2. db/schema.sql loads into SQLite.
3. The ClaimStatus enum, the claims.status CHECK constraint and the state diagram (in the LLD and in
   diagrams/claim_states.mmd) list the same states.
4. Every operationId (except health probes) appears in at least one sequence diagram.
5. No agent in config/agent_policy.yaml has write access, and each has limits, an output schema and on_violation.
6. The failure table in the LLD runs from F1 without gaps (at least 10 rows) and every row has detection, handling and impact.
Usage:  python tools/check_lld.py
"""
import re
import sqlite3
import sys
from pathlib import Path

import yaml
from openapi_spec_validator import validate
from openapi_spec_validator.readers import read_from_filename

ROOT = Path(__file__).resolve().parent.parent


def check(root=ROOT):
    problems, notes = [], []
    spec_dict, _ = read_from_filename(str(root / "api" / "claimpilot-openapi.yaml"))
    try:
        validate(spec_dict)
        notes.append(f"OpenAPI {spec_dict['openapi']} valid")
    except Exception as e:                                      # noqa: BLE001 (report any validator error)
        problems.append(f"OpenAPI invalid: {str(e).splitlines()[0]}")
    sql = (root / "db" / "schema.sql").read_text(encoding="utf-8")
    con = sqlite3.connect(":memory:")
    con.executescript(sql)
    tables = [r[0] for r in con.execute("select name from sqlite_master where type='table' order by name")]
    notes.append(f"{len(tables)} tables load in SQLite")
    api_states = set(spec_dict["components"]["schemas"]["ClaimStatus"]["enum"])
    m = re.search(r"status\s+TEXT NOT NULL CHECK \(status IN \((.*?)\)\)", sql, re.S)
    db_states = set(re.findall(r"'(\w+)'", m.group(1))) if m else set()
    lld = (root / "lld" / "ClaimPilot_LLD.md").read_text(encoding="utf-8")
    state_block = re.search(r"stateDiagram-v2(.*?)```", lld, re.S).group(1)
    mmd = (root / "diagrams" / "claim_states.mmd").read_text(encoding="utf-8")
    read_states = lambda t: set(re.findall(r"\b([a-z_]+)\b\s*-->", t)) | set(re.findall(r"-->\s*([a-z_]+)", t))   # noqa: E731
    for name, states in (("db CHECK", db_states), ("state diagram", read_states(state_block)), ("claim_states.mmd", read_states(mmd))):
        if states != api_states:
            problems.append(f"status mismatch: {name} has {sorted(states ^ api_states)} different from OpenAPI ClaimStatus")
    notes.append(f"{len(api_states)} claim states agree" if not any("status mismatch" in p for p in problems) else "claim states differ")
    ops = [op["operationId"] for path in spec_dict["paths"].values() for op in path.values()
           if isinstance(op, dict) and "operationId" in op and "health" not in op.get("tags", [])]
    seq = "\n".join(p.read_text(encoding="utf-8") for p in sorted((root / "diagrams").glob("seq_*.mmd")))
    missing = [o for o in ops if o not in seq]
    problems += [f"operationId {o} is not in any sequence diagram" for o in missing]
    notes.append(f"{len(ops) - len(missing)}/{len(ops)} operations appear in sequences")
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lld.splitlines() if re.match(r"\| F\d+ \|", line)]
    if [r[0] for r in rows] != [f"F{i}" for i in range(1, max(len(rows), 10) + 1)]:
        problems.append(f"failure table: expected F1 to F{max(len(rows), 10)} in order, found {[r[0] for r in rows]}")
    problems += [f"failure table: {r[0]} has an empty cell" for r in rows if len(r) < 5 or not all(r)]
    policy = yaml.safe_load((root / "config" / "agent_policy.yaml").read_text(encoding="utf-8"))
    for name, a in policy["agents"].items():
        if a.get("may_write"):
            problems.append(f"agent {name} may write: {a['may_write']}")
        problems += [f"agent {name}: tool {t['name']} is not read-only" for t in a.get("tools", []) if t.get("access") != "read"]
        problems += [f"agent {name}: missing {k}" for k in ("limits", "output_schema", "on_violation") if k not in a]
    notes.append(f"{len(policy['agents'])} agents read-only with limits")
    return problems, notes


if __name__ == "__main__":
    problems, notes = check()
    for n in notes:
        print("  ", n)
    print("LLD checks:", "OK" if not problems else f"{len(problems)} problem(s)")
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
