"""Assess a legacy Java (Maven) project before an upgrade: what it runs on, what is out of support, and what the upgrade
will touch. Writes a Markdown report you can put in front of the client. Standard library only.

    python assess.py petclinic                 # prints the summary, writes assessment.md
Support dates come from support.json (checked dates and sources inside); refresh them before each engagement.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
NS = {"m": "http://maven.apache.org/POM/4.0.0"}
# javax packages that are NOT renamed to jakarta (they belong to the JDK or keep their own javax API, like JCache)
JAVAX_STAYS = ("javax.cache", "javax.sql", "javax.crypto", "javax.net", "javax.security", "javax.naming", "javax.management", "javax.annotation.processing")
RENAMED = {"mysql:mysql-connector-java": "com.mysql:mysql-connector-j"}


def pom_facts(pom: Path) -> dict:
    root = ET.parse(pom).getroot()
    props = {p.tag.split("}")[1]: (p.text or "").strip() for p in (root.find("m:properties", NS) if root.find("m:properties", NS) is not None else [])}
    resolve = lambda v: re.sub(r"\$\{([^}]+)\}", lambda m: props.get(m.group(1), m.group(0)), v or "")
    parent = root.find("m:parent", NS)
    deps = [(d.findtext("m:groupId", "", NS), d.findtext("m:artifactId", "", NS), resolve(d.findtext("m:version", "", NS)))
            for d in root.iterfind(".//m:dependencies/m:dependency", NS)]
    plugins = [(p.findtext("m:artifactId", "", NS), resolve(p.findtext("m:version", "", NS)))
               for p in root.iterfind("m:build/m:plugins/m:plugin", NS)]
    return {"parent": (parent.findtext("m:artifactId", "", NS), parent.findtext("m:version", "", NS)) if parent is not None else None,
            "java": props.get("java.version", "?"), "deps": deps, "plugins": plugins}


def scan_sources(root: Path) -> dict:
    imports, files = Counter(), Counter()
    junit4, java_files = 0, 0
    for f in root.rglob("*.java"):
        java_files += 1
        text = f.read_text(encoding="utf-8", errors="replace")
        for pkg in set(re.findall(r"^import (javax\.[a-z]+)", text, re.M)):
            files[pkg] += 1
        for pkg in re.findall(r"^import (javax\.[a-z]+)", text, re.M):
            imports[pkg] += 1
        junit4 += bool(re.search(r"^import org\.junit\.(Test|Before|After|Assert|runner)", text, re.M))
    return {"java_files": java_files, "javax_imports": imports, "javax_files": files, "junit4_files": junit4}


def wrapper(root: Path, rel: str) -> str:
    p = root / rel
    if not p.exists():
        return "none"
    m = re.search(r"(apache-maven|gradle)-([\d.]+)-bin", p.read_text())
    return m.group(2) if m else "?"


def compose_images(root: Path) -> list[str]:
    out = []
    for f in list(root.glob("docker-compose*.y*ml")) + list(root.glob("compose*.y*ml")):
        out += re.findall(r"image:\s*([\w./-]+:[\w.-]+)", f.read_text())
    return out


def support_line(images: list[str], support: dict) -> list[str]:
    rows = []
    for img in images:
        key = next((k for k in support["images"] if img == k or img.startswith(k + ".")), None)
        rows.append(f"| Container image `{img}` | {support['images'][key] if key else 'check the vendor support page'} |")
    return rows


def assess(root: Path, today: str | None = None) -> tuple[str, dict]:
    support = json.loads((HERE / "support.json").read_text())
    today = today or date.today().isoformat()
    pom = pom_facts(root / "pom.xml")
    src = scan_sources(root / "src")
    boot = pom["parent"][1] if pom["parent"] else "?"
    line = ".".join(boot.split(".")[:2])
    oss_end = support["spring-boot"].get(line, {}).get("oss_end", "?")
    out_of_support = oss_end != "?" and oss_end < today
    renamed = [f"{g}:{a}" for g, a, _ in pom["deps"] if f"{g}:{a}" in RENAMED]
    move = {k: v for k, v in src["javax_imports"].items() if not k.startswith(JAVAX_STAYS)}
    stays = {k: v for k, v in src["javax_imports"].items() if k.startswith(JAVAX_STAYS)}
    builds = [b for b in ("pom.xml", "build.gradle", "build.gradle.kts") if (root / b).exists()]
    facts = {"spring_boot": boot, "oss_end": oss_end, "out_of_support": out_of_support, "java": pom["java"],
             "javax_to_move": sum(move.values()), "javax_files": sum(src["javax_files"][k] for k in move),
             "junit4_files": src["junit4_files"], "renamed": renamed, "builds": builds}
    L = [f"# Upgrade assessment: {root.name}", "", f"Assessed {today}. Support dates from support.json (checked {support['checked']}).", "",
         "## Summary", "| Item | Finding |", "|---|---|",
         f"| Build files | {', '.join(builds)}{' (two builds to keep in step: upgrade both or drop one)' if len(builds) > 1 else ''} |",
         f"| Java target | {pom['java']} ({support['java_lts'].get(pom['java'].replace('1.', ''), 'non-LTS')}) |",
         f"| Spring Boot | {boot}: open-source support {'ENDED' if out_of_support else 'until'} {oss_end} |",
         f"| Java files | {src['java_files']} |",
         f"| javax imports to move to jakarta | {sum(move.values())} in {facts['javax_files']} files ({', '.join(f'{k} {v}' for k, v in sorted(move.items(), key=lambda kv: -kv[1]))}) |",
         f"| javax imports that stay | {', '.join(f'{k} {v}' for k, v in stays.items()) or 'none'} (not part of the jakarta rename) |",
         f"| JUnit 4 test files | {src['junit4_files']} |",
         f"| Maven wrapper / Gradle wrapper | {wrapper(root, '.mvn/wrapper/maven-wrapper.properties')} / {wrapper(root, 'gradle/wrapper/gradle-wrapper.properties')} |"]
    L += [f"| Renamed artifact | `{r}` is now `{RENAMED[r]}` |" for r in renamed]
    L += support_line(compose_images(root), support)
    L += ["", "## Build plugins with pinned versions", "| Plugin | Version |", "|---|---|"]
    L += [f"| {a} | {v} |" for a, v in pom["plugins"] if v]
    L += ["", "## Recommended path (one reviewable commit per step)",
          "| Step | How | Proof |", "|---|---|---|",
          "| 0. Golden master of today's behavior | characterize.py record against the legacy build | golden/legacy-java8.json |",
          "| 1. Spring Boot 3.5 (Java 17, javax to jakarta, JUnit 5) | OpenRewrite UpgradeSpringBoot_3_5 | mvn verify + characterize.py check |",
          "| 2. Java 21 | OpenRewrite UpgradeToJava21 | mvn verify + characterize.py check |",
          f"| 3. Spring Boot 4.x ({'4.0 ends ' + support['spring-boot']['4.0']['oss_end']}) | OpenRewrite UpgradeSpringBoot_4_0, then newest 4.x parent | mvn verify + characterize.py check |",
          "| 4. What recipes cannot do | AI agent (GitHub Copilot modernization or a coding agent) for the leftovers, reviewed as a pull request | same checks |",
          "", "Sources: " + "; ".join(support["sources"].values())]
    return "\n".join(L) + "\n", facts


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "petclinic")
    report, facts = assess(target)
    (HERE / "assessment.md").write_text(report)
    for k, v in facts.items():
        print(f"{k:<16} {v}")
    print("written: assessment.md")
