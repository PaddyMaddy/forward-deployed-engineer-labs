"""Move GET /vets from the monolith to vets-service step by step, with a guard before every step up and a rollback
that is always allowed. Writes gateway/routes/vets.conf, checks it with `nginx -t` and reloads nginx (no restart,
no dropped connections).

    python shift_traffic.py status
    python shift_traffic.py shadow          # parallel run: clients get the monolith's answer, vets-service is compared
    python shift_traffic.py 10              # 10% of requests to vets-service (guarded), then 50, then 100 (no skipping)
    python shift_traffic.py rollback        # everything back to the monolith (never guarded)
    python shift_traffic.py watch           # auto-rollback when vets-service starts failing
Guard (all must hold to go up): at least 30 parallel-run comparisons since the last rollback, the last 30 all identical
(a candidate error counts as a difference); and when vets-service already serves traffic: its 5xx rate since the last change at most 1% (20+ requests);
and in the parallel run the candidate's p95 latency is at most 50% above the primary's (from the comparator's stats).
Standard library only.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUTE = HERE / "gateway/routes/vets.conf"
ACCESS = HERE / "gateway/logs/access.jsonl"
REPORT = HERE / "reports/parallel-run.jsonl"
HISTORY = HERE / "traffic-history.jsonl"
STEPS = (0, 10, 50, 100)
MIN_COMPARED, MIN_SERVED, MAX_5XX, WATCH_WINDOW, WATCH_5XX = 30, 20, 0.01, 20, 0.05
STATS_URL, MAX_P95_RATIO = "http://127.0.0.1:9983/__parallel/stats", 1.5
OVERRIDE = "    vets-service  vets_service;\n    monolith      monolith;\n"
RELOAD = [["docker", "compose", "exec", "-T", "gateway", "nginx", "-t", "-q"],
          ["docker", "compose", "exec", "-T", "gateway", "nginx", "-s", "reload"]]


def render(mode: str) -> str:
    """mode: monolith | shadow | split N | vets-service"""
    head = f"# mode: {mode}\n# Written by shift_traffic.py at {time.strftime('%Y-%m-%d %H:%M:%S')}. Header X-Route-To overrides for testers.\n"
    if mode == "monolith":
        return head + "map $http_x_route_to $vets_target {\n    default       monolith;\n" + OVERRIDE + "}\n"
    if mode == "shadow":
        return head + "map $http_x_route_to $vets_target {\n    default       comparator;\n" + OVERRIDE + "}\n"
    if mode == "vets-service":
        return head + "map $http_x_route_to $vets_target {\n    default       vets_service;\n" + OVERRIDE + "}\n"
    pct = int(mode.split()[1])
    return (head + 'split_clients "${request_id}" $vets_split {\n' + f"    {pct}%  vets_service;\n    *    monolith;\n}}\n"
            + "map $http_x_route_to $vets_target {\n    default       $vets_split;\n" + OVERRIDE + "}\n")


def current() -> str:
    first = ROUTE.read_text().splitlines()[0] if ROUTE.exists() else ""
    return first.removeprefix("# mode: ") if first.startswith("# mode: ") else "monolith"


def share(mode: str) -> int:
    fixed = {"monolith": 0, "shadow": 0, "vets-service": 100}
    return fixed[mode] if mode in fixed else int(mode.split()[1])


def _lines(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []


def last_change() -> str:
    h = _lines(HISTORY)
    return h[-1]["time"] if h else ""


def last_rollback() -> str:
    h = [x for x in _lines(HISTORY) if x["mode"] == "monolith"]
    return h[-1]["time"] if h else ""


def read_stats() -> dict:
    """The comparator's stats document, or an empty one when it can't be reached (then the guard refuses)."""
    try:
        with urllib.request.urlopen(STATS_URL, timeout=3) as r:
            return json.load(r)
    except OSError:
        return {}


def latency_problem(stats: dict) -> str | None:
    old, new = stats.get("primary_p95_ms"), stats.get("candidate_p95_ms")
    if old is None or new is None:
        return "parallel run: no latency figures from the comparator"
    if new > old * MAX_P95_RATIO:
        return f"parallel run: p95 latency {new:.0f} ms against {old:.0f} ms (max {MAX_P95_RATIO - 1:.0%} higher)"
    return None


def guard(target_share: int) -> list[str]:
    problems = []
    since_rollback = last_rollback()[:19]                   # evidence from before a rollback does not count again
    recent = [r for r in _lines(REPORT) if r["time"][:19] >= since_rollback][-MIN_COMPARED:]
    if len(recent) < MIN_COMPARED:
        problems.append(f"parallel run: only {len(recent)} comparisons (need {MIN_COMPARED}); run shadow mode with traffic first")
    else:
        bad = [r for r in recent if not r["same"]]
        if bad:
            problems.append(f"parallel run: {len(bad)} of the last {len(recent)} differ, e.g. {bad[-1]['why']}")
    if share(current()) > 0:
        since = last_change()
        served = [a for a in _lines(ACCESS) if a.get("route") == "vets_service" and a["uri"].startswith("/vets") and a["time"][:19] >= since[:19]]
        if len(served) < MIN_SERVED:
            problems.append(f"vets-service served only {len(served)} requests since the last change (need {MIN_SERVED})")
        else:
            errors = sum(a["status"] >= 500 for a in served)
            if errors / len(served) > MAX_5XX:
                problems.append(f"vets-service 5xx rate {errors}/{len(served)} since the last change (max {MAX_5XX:.0%})")
    if (slow := latency_problem(read_stats())):
        problems.append(slow)
    return problems


def apply(mode: str, reload: bool = True, reason: str = "") -> None:
    old = ROUTE.read_text() if ROUTE.exists() else None
    ROUTE.write_text(render(mode))
    if reload:
        for cmd in RELOAD:
            if subprocess.run(cmd, cwd=HERE).returncode:
                if old is not None:
                    ROUTE.write_text(old)
                sys.exit(f"nginx refused the new route ({' '.join(cmd[-2:])}): previous route restored")
        time.sleep(1)                                        # let the old nginx workers finish their requests
    with HISTORY.open("a") as f:
        f.write(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()), "mode": mode, "reason": reason}) + "\n")
    print(f"route for GET /vets: {mode} ({share(mode)}% to vets-service){' - ' + reason if reason else ''}")


def watch(interval: float = 2.0, reload: bool = True, max_rounds: int | None = None) -> int:
    """Roll back by itself when vets-service fails: 5xx above 5% in its last 20 requests."""
    start = len(_lines(ACCESS))
    print(f"watching vets-service (window {WATCH_WINDOW} requests, rollback above {WATCH_5XX:.0%} 5xx); mode {current()}", flush=True)
    rounds = 0
    while max_rounds is None or rounds < max_rounds:
        rounds += 1
        served = [a for a in _lines(ACCESS)[start:] if a.get("route") == "vets_service"][-WATCH_WINDOW:]
        errors = sum(a["status"] >= 500 for a in served)
        if len(served) >= WATCH_WINDOW // 2 and errors / len(served) > WATCH_5XX:
            print(f"ALERT: vets-service 5xx {errors}/{len(served)} -> automatic rollback", flush=True)
            apply("monolith", reload, reason=f"auto rollback: vets-service 5xx {errors}/{len(served)}")
            return 3
        time.sleep(interval)
    return 0


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "status"
    reload = "--no-reload" not in argv
    if cmd == "status":
        r = _lines(REPORT)
        print(f"mode: {current()} ({share(current())}% to vets-service); parallel-run comparisons: {len(r)}, "
              f"different: {sum(not x['same'] for x in r)}; guard for next step: {guard(100) or 'OK'}")
        return 0
    if cmd == "rollback":
        apply("monolith", reload, reason="manual rollback")
        return 0
    if cmd == "watch":
        return watch(reload=reload)
    if cmd == "shadow":
        apply("shadow", reload, reason="parallel run")
        return 0
    pct = int(cmd)
    mode = "vets-service" if pct == 100 else "monolith" if pct == 0 else f"split {pct}"
    up = pct > share(current())
    if up and "--force" not in argv:
        nxt = next(x for x in STEPS if x > share(current()))
        problems = [f"one step at a time: next step is {nxt}%"] if pct > nxt else guard(pct)
        if problems:
            print("REFUSED: " + "; ".join(problems))
            return 2
    apply(mode, reload, reason=("forced: guard skipped" if "--force" in argv else "guard passed") if up else "step down")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
