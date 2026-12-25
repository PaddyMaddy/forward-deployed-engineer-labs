"""Group VMware VMs (RVTools vInfo export) into applications and migration waves: the same idea AWS Transform for
migrations automates with discovered server and network data. Powered-off VMs are flagged for retirement review.

    python vmware/plan_waves.py vmware/rvtools_vinfo_sample.csv
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from graphlib import TopologicalSorter
from pathlib import Path


def tags(annotation: str) -> dict:
    return dict(x.split("=", 1) for x in annotation.split(";") if "=" in x)


def plan(path: Path) -> tuple[dict, list[list[str]], list[str]]:
    apps, deps, retire = defaultdict(list), defaultdict(set), []
    for r in csv.DictReader(path.open(encoding="utf-8")):
        t = tags(r["Annotation"])
        if r["Powerstate"] != "poweredOn":
            retire.append(f"{r['VM']} ({t.get('app', '?')})")
            continue
        apps[t["app"]].append(r)
        if "depends" in t and t["depends"] != t["app"]:
            deps[t["app"]].add(t["depends"])
    ts = TopologicalSorter({a: deps[a] & set(apps) for a in apps})
    ts.prepare()
    waves = []
    while ts.is_active():
        ready = sorted(ts.get_ready())
        waves.append(ready)
        ts.done(*ready)
    return apps, waves, retire


if __name__ == "__main__":
    apps, waves, retire = plan(Path(sys.argv[1]))
    for n, wave in enumerate(waves, 1):
        print(f"Wave {n}: " + "; ".join(f"{a} ({len(apps[a])} VMs, {sum(int(v['CPUs']) for v in apps[a])} vCPU, "
                                         f"{sum(int(v['Memory']) for v in apps[a]) // 1024} GiB, networks {sorted({v['Network #1'] for v in apps[a]})})" for a in wave))
    print("Retirement review (powered off): " + ", ".join(retire))
