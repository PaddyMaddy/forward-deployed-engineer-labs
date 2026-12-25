"""Check the governance checklist and data-flow record, and write governance/governance_report.md (with a Mermaid
data-flow diagram). Exit code 1 = not ready for go-live (a must item is not done, evidence is missing, or the
record contradicts the running configuration). Usage: python build_record.py [--checklist starter/governance/checklist.yaml]
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
REQUIRED_FLOW = {"id", "from", "to", "data", "region", "protection"}


def check(checklist: Path = ROOT / "governance" / "checklist.yaml") -> tuple[list[str], dict, dict, dict]:
    cl = yaml.safe_load(Path(checklist).read_text(encoding="utf-8"))
    rec = yaml.safe_load((ROOT / "governance" / "data_flow_record.yaml").read_text(encoding="utf-8"))
    ret = yaml.safe_load((ROOT / "config" / "retention.yaml").read_text(encoding="utf-8"))
    evidence = json.loads((ROOT / "evidence" / "controls_check.json").read_text(encoding="utf-8")) if (ROOT / "evidence" / "controls_check.json").exists() else {}
    blockers = []
    for it in cl["items"]:
        if not (ROOT / it["evidence"]).exists():
            blockers.append(f"{it['id']}: evidence file missing ({it['evidence']})")
        if it["must"] and it["status"] not in ("done", "n/a"):
            blockers.append(f"{it['id']}: must item is {it['status']} ({it['requirement'][:60]}...)")
        if it["id"] in evidence and not evidence[it["id"]]["pass"]:
            blockers.append(f"{it['id']}: live control check failed")
    for fl in rec["flows"]:
        if REQUIRED_FLOW - set(fl):
            blockers.append(f"flow {fl.get('id')}: missing {sorted(REQUIRED_FLOW - set(fl))}")
        if fl["region"] != rec["home_region"]:
            blockers.append(f"flow {fl['id']}: leaves the home region {rec['home_region']}")
    for cls, days in rec["retention"].items():
        if ret["classes"][cls]["days"] != days:
            blockers.append(f"retention {cls}: record says {days} days, config says {ret['classes'][cls]['days']}")
    by_fw = defaultdict(Counter)
    for it in cl["items"]:
        by_fw[it["framework"]][it["status"]] += 1
    return blockers, cl, rec, by_fw


def report(blockers, cl, rec, by_fw) -> str:
    lines = [f"# Governance report: {cl['system']}", "", f"Go-live: **{'NOT READY' if blockers else 'READY'}**", "",
             "| Framework | done | partial | todo | n/a |", "|---|---|---|---|---|"]
    lines += [f"| {fw} | {c['done']} | {c['partial']} | {c['todo']} | {c['n/a']} |" for fw, c in by_fw.items()]
    lines += ["", "## Blockers"] + ([f"- {b}" for b in blockers] or ["- none"])
    lines += ["", "## Data flow", "```mermaid", "flowchart LR"]
    nodes = {}
    for fl in rec["flows"]:
        for n in (fl["from"], fl["to"]):
            nodes.setdefault(n, f"N{len(nodes)}")
        lines.append(f"    {nodes[fl['from']]}[{fl['from']}] -->|{fl['id']}: {', '.join(fl['data'])}| {nodes[fl['to']]}[{fl['to']}]")
    lines += ["```", "", "## Open items"] + [f"- {i['id']} ({i['status']}, owner {i['owner']}): {i['requirement']}" for i in cl["items"] if i["status"] in ("partial", "todo")]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--checklist", default=str(ROOT / "governance" / "checklist.yaml"))
    b, cl, rec, fw = check(Path(ap.parse_args().checklist))
    (ROOT / "governance" / "governance_report.md").write_text(report(b, cl, rec, fw), encoding="utf-8")
    for name, c in fw.items():
        print(f"{name:<44} done {c['done']}  partial {c['partial']}  todo {c['todo']}  n/a {c['n/a']}")
    print("go-live:", "NOT READY" if b else "READY")
    for x in b:
        print("  BLOCKER", x)
    sys.exit(1 if b else 0)
