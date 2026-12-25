"""brd_lint.py: catch the usual BRD problems before a review meeting.

- required sections present;
- requirement ids unique and in sequence per prefix (FR, DR, IR);
- every requirement says "shall" (testable obligation), and no vague words (fast, user-friendly, easy, robust, flexible,
  as appropriate, etc., and/or, TBD);
- priority is Must, Should, Could or Won't (MoSCoW);
- every FR is covered by at least one acceptance criterion, and every AC has Given / When / Then;
- an Approved version has a sign-off table with at least one Approved row.
Usage:  python tools/brd_lint.py final/BRD_ClaimPilot_v1.0.md
"""
import re
import sys
from pathlib import Path

SECTIONS = ["Document control", "Executive summary", "Business problem", "Objectives and success metrics", "Scope", "Stakeholders",
            "Current state", "Future state", "Functional requirements", "Data requirements", "Integration requirements",
            "Non-functional requirements", "Acceptance criteria", "Assumptions, constraints and dependencies", "Risks", "Glossary", "Sign-off"]
VAGUE = ["fast", "user-friendly", "user friendly", "easy", "robust", "flexible", "as appropriate", "etc.", "and/or", "tbd", "seamless", "intuitive"]
MOSCOW = {"Must", "Should", "Could", "Won't"}


def rows(text):
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines() if re.match(r"^\| (FR|DR|IR|AC)-\d+", line)]


def lint(path):
    text = Path(path).read_text(encoding="utf-8")
    problems = [f"missing section: {s}" for s in SECTIONS if not re.search(rf"^## \d+\. {re.escape(s)}", text, re.M)]
    reqs, acs = {}, []
    for r in rows(text):
        rid = r[0]
        if rid.startswith("AC-"):
            acs.append(r)
            continue
        if rid in reqs:
            problems.append(f"{rid}: id used twice")
        reqs[rid] = r
        statement = r[1].lower()
        if " shall " not in f" {statement} ":
            problems.append(f"{rid}: no 'shall' (not a testable requirement)")
        problems += [f"{rid}: vague word '{w}'" for w in VAGUE if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", statement)]
        if len(r) < 3 or r[2] not in MOSCOW:
            problems.append(f"{rid}: priority '{r[2] if len(r) > 2 else ''}' is not Must / Should / Could / Won't")
    for prefix in ("FR", "DR", "IR"):
        nums = [int(k.split("-")[1]) for k in reqs if k.startswith(prefix)]
        if nums and sorted(nums) != list(range(1, len(nums) + 1)):
            problems.append(f"{prefix} ids are not 01..{len(nums):02d} in sequence")
    covered = set()
    for a in acs:
        if len(a) < 5 or not all(a[2:5]):
            problems.append(f"{a[0]}: needs Given, When and Then")
        covered |= set(re.findall(r"FR-\d+", a[1]))
    problems += [f"{fr}: no acceptance criterion" for fr in reqs if fr.startswith("FR-") and fr not in covered]
    if re.search(r"^\| [\d.]+ \| [\d-]+ \| Approved \|", text, re.M) and not re.search(r"^\|.*\| Approved( \(.*\))? \| \d{4}-\d{2}-\d{2} \|$", text, re.M):
        problems.append("marked Approved but the sign-off table has no approval")
    return problems, {"FR": sum(k.startswith("FR") for k in reqs), "DR": sum(k.startswith("DR") for k in reqs),
                      "IR": sum(k.startswith("IR") for k in reqs), "AC": len(acs)}


if __name__ == "__main__":
    problems, counts = lint(sys.argv[1])
    print(" ".join(f"{k} {v}" for k, v in counts.items()) + ": " + ("OK" if not problems else f"{len(problems)} problem(s)"))
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
