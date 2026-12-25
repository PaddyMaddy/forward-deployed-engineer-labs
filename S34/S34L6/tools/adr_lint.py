"""adr_lint.py: check MADR 4.0 decision records before they are merged.

Rules: file name NNNN-short-title.md; numbers start at 0001 with no gaps; front matter with status and date (YYYY-MM-DD);
status is proposed | rejected | accepted | deprecated | superseded by ADR-NNNN (and that ADR exists); required headings;
at least two considered options; the chosen option is one of the considered options.
Usage:  python tools/adr_lint.py docs/adr
"""
import re
import sys
from pathlib import Path

REQUIRED = ["Context and Problem Statement", "Considered Options", "Decision Outcome"]
STATUS = re.compile(r"^(proposed|rejected|accepted|deprecated|superseded by ADR-(\d{4}))$")


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line) if m else {}


def lint(folder):
    files = sorted(p for p in Path(folder).glob("*.md") if p.name.lower() != "readme.md")
    problems, numbers = [], []
    for p in files:
        name = p.name
        m = re.match(r"^(\d{4})-[a-z0-9]+(-[a-z0-9]+)*\.md$", name)
        if not m:
            problems.append(f"{name}: file name must be NNNN-lowercase-words.md")
            continue
        numbers.append(int(m.group(1)))
        text = p.read_text(encoding="utf-8")
        fm = {k.strip(): v.strip() for k, v in front_matter(text).items()}
        st = STATUS.match(fm.get("status", ""))
        if not st:
            problems.append(f"{name}: status '{fm.get('status', '')}' is not a MADR status")
        elif st.group(2) and not list(Path(folder).glob(f"{st.group(2)}-*.md")):
            problems.append(f"{name}: superseded by ADR-{st.group(2)}, which does not exist")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fm.get("date", "")):
            problems.append(f"{name}: date must be YYYY-MM-DD")
        problems += [f"{name}: missing section '{h}'" for h in REQUIRED if f"## {h}" not in text]
        opts = re.search(r"## Considered Options\n(.*?)\n## ", text, re.S)
        options = re.findall(r"^\* (.+)$", opts.group(1), re.M) if opts else []
        if len(options) < 2:
            problems.append(f"{name}: needs at least two considered options")
        chosen = re.search(r'Chosen option: "(.+?)"', text)
        if not chosen:
            problems.append(f"{name}: no 'Chosen option: \"...\"' line")
        elif not any(o.strip("` ").startswith(chosen.group(1).strip("` ")) or chosen.group(1).strip("` ") in o for o in options):
            problems.append(f"{name}: chosen option '{chosen.group(1)}' is not one of the considered options")
    expected = list(range(1, len(numbers) + 1))
    if sorted(numbers) != expected:
        problems.append(f"numbering has gaps or duplicates: {sorted(numbers)}")
    return problems, len(files)


if __name__ == "__main__":
    problems, n = lint(sys.argv[1] if len(sys.argv) > 1 else "docs/adr")
    print(f"{n} ADRs checked: " + ("OK" if not problems else f"{len(problems)} problem(s)"))
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
