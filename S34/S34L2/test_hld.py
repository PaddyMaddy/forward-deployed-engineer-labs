import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import check_hld  # noqa: E402
import make_drawio  # noqa: E402


def test_final_hld_passes_the_review_checks():
    problems, summary = check_hld.check(HERE / "hld" / "ClaimPilot_HLD.md", HERE / "diagrams" / "claimpilot_hld.drawio")
    assert problems == []
    assert summary == "13 NFRs, 31 components, 13 NFRs traced"


def test_the_starter_template_is_flagged():
    problems, _ = check_hld.check(HERE / "starter" / "hld" / "HLD_template.md")
    assert "NFR-01: target has no number ('empty')" in problems
    assert "NFR-02: no verification method" in problems
    assert "NFR-01: not traced to a component" in problems


def test_drawio_file_is_what_the_generator_makes_and_is_well_formed():
    layout = json.loads((HERE / "diagrams" / "hld_layout.json").read_text(encoding="utf-8"))
    xml = make_drawio.build(layout)
    assert xml == (HERE / "diagrams" / "claimpilot_hld.drawio").read_text(encoding="utf-8")
    root = ET.fromstring(xml)
    cells = {c.get("id"): c for c in root.iter("mxCell")}
    edges = [c for c in cells.values() if c.get("edge") == "1"]
    assert len(edges) == len(layout["edges"])
    assert all(e.get("source") in cells and e.get("target") in cells for e in edges)


def test_cli_exit_code():
    r = subprocess.run([sys.executable, "tools/check_hld.py", "hld/ClaimPilot_HLD.md", "diagrams/claimpilot_hld.drawio"],
                       cwd=HERE, capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.startswith("OK")
