"""Assessment report: portfolio scores and strategies for every application, plus evidence from code and data
archaeology for the mainframe applications, in one markdown report and one workbook.

    python get_carddemo.py
    python build_report.py --code carddemo/app          # -> out/assessment_report.md, out/portfolio_assessment.xlsx
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import scoring
from archaeology.cobol_scan import scan
from archaeology.jcl import lineage
from archaeology.rules import candidates

HERE = Path(__file__).resolve().parent


def code_evidence(code_root: Path) -> dict:
    progs = scan(code_root)
    cbl = code_root / "cbl" if (code_root / "cbl").is_dir() else next((d for d in code_root.rglob("cbl") if d.is_dir()), code_root)
    jcl_dir = code_root / "jcl" if (code_root / "jcl").is_dir() else next((d for d in code_root.rglob("jcl") if d.is_dir()), None)
    batch = [p for p in progs.values() if p.kind == "batch"]
    flows = {}
    for job in sorted(jcl_dir.glob("*.jcl"))[:200] if jcl_dir else []:
        rows = [r for r in lineage(job, cbl) if r["mode"] not in ("(utility)",)]
        if rows and any(r["direction"] in ("writes", "updates") for r in rows):
            flows[job.stem.upper()] = rows
    rules = {p.name: len(candidates(cbl / p.file)) for p in batch if (cbl / p.file).exists()}
    copy_use = Counter(c for p in progs.values() for c in p.copybooks)
    return {"programs": len(progs), "batch": len(batch), "cics": len(progs) - len(batch),
            "lines": sum(p.lines for p in progs.values()),
            "heuristic_edges": sum("heuristic" in c["resolved_by"] for p in progs.values() for c in p.calls),
            "batch_flows": flows, "rule_candidates": dict(sorted(rules.items(), key=lambda x: -x[1])[:5]),
            "top_copybooks": copy_use.most_common(3)}


def build(code_root: Path | None, out: Path, today: str) -> str:
    w = json.loads((HERE / "config" / "scoring_weights.json").read_text())
    apps = scoring.load(HERE / "data" / "app_portfolio.csv")
    scoring.score(apps, w)
    plan = scoring.waves(apps, w["wave_capacity"])
    ev = code_evidence(code_root) if code_root else None
    by = Counter(a.strategy for a in apps)
    L = [f"# Application assessment: PaddyMaddy (sample portfolio)", "", f"Prepared {today}. Scores from `data/app_portfolio.csv` "
         "with the weights in `config/scoring_weights.json`; evidence from static analysis where marked.", "",
         "## Summary", "", f"- {len(apps)} applications: " + ", ".join(f"{n} {k}" for k, n in by.most_common()) + ".",
         f"- {len(plan)} migration waves for the applications that move; the mainframe applications run as an incremental refactor program.",
         f"- Annual run cost in scope: USD {sum(a.cost for a in apps):,}; retiring {by['Retire']} applications saves USD "
         f"{sum(a.cost for a in apps if a.strategy == 'Retire'):,} a year.", "",
         "## Strategy per application", "", "| App | Name | Platform | Value | Health | TIME | Strategy | Why |", "|---|---|---|---|---|---|---|---|"]
    for a in sorted(apps, key=lambda a: (-a.value, a.health)):
        L.append(f"| {a.app_id} | {a.name} | {a.platform} | {a.value} | {a.health} | {a.quadrant} | **{a.strategy}** | {a.why} |")
    L += ["", "## Waves", ""] + [f"- Wave {n}: " + ", ".join(f"{i} ({next(a.name for a in apps if a.app_id == i)})" for i in wave) for n, wave in enumerate(plan, 1)]
    L += ["- Refactor program: " + ", ".join(a.app_id for a in apps if a.strategy == "Refactor") + " (strangler fig, parallel run)"]
    if ev:
        L += ["", "## Evidence: mainframe code base (APP-01, APP-02)", "",
              f"- {ev['programs']} COBOL programs ({ev['batch']} batch, {ev['cics']} CICS; core application plus its optional extension modules), {ev['lines']:,} source lines.",
              f"- {ev['heuristic_edges']} program-to-program links are table-driven (resolved by heuristic): confirm them with runtime traces before cutting anything out.",
              "- Most shared copybooks (change them and many programs change): " + ", ".join(f"{k} ({n})" for k, n in ev["top_copybooks"]) + ".",
              "- Batch programs with the most business-rule candidates: " + ", ".join(f"{k} ({n})" for k, n in ev["rule_candidates"].items()) + ".",
              "", "### Batch jobs that change data", "", "| Job | Program | DD | Direction | Dataset |", "|---|---|---|---|---|"]
        for job, rows in list(ev["batch_flows"].items())[:6]:
            L += [f"| {job} | {r['program']} | {r['dd']} | {r['direction']} | {r['dataset']} |" for r in rows if r["direction"] in ("writes", "updates")]
    L += ["", "## Risks and open questions", "",
          "- Knowledge: APP-01 and APP-02 have team knowledge 1/5; pair every AI-generated explanation with a reviewer and keep the verification report.",
          "- Data: CardDemo's ASCII account extract has the group id where the copybook says ACCT-ADDR-ZIP: confirm the real layout with the data owner.",
          "- Vendor support already ended for APP-03, APP-06, APP-08, APP-10: security exceptions needed until their wave.",
          "", "## Next steps", "", "1. Review this report with the business owners; change weights in the config file, not by hand.",
          "2. Start wave 1 planning and the APP-01/APP-02 characterization tests.",
          "3. Re-run this report whenever the portfolio file changes (it is generated)."]
    md = "\n".join(L) + "\n"
    out.mkdir(parents=True, exist_ok=True)
    (out / "assessment_report.md").write_text(md, encoding="utf-8")
    scoring.to_xlsx(apps, plan, out / "portfolio_assessment.xlsx")
    return md


if __name__ == "__main__":
    args = sys.argv[1:]
    code = Path(args[args.index("--code") + 1]) if "--code" in args else None
    md = build(code, HERE / "out", str(date(2026, 11, 30)))
    print("\n".join(md.splitlines()[:12]))
    print("...\nwritten out/assessment_report.md and out/portfolio_assessment.xlsx")
