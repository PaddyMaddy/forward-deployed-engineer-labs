"""check_bpmn.py: structural checks for a BPMN 2.0 file (offline). Optional XSD validation with --xsd <folder>.

Checks: well-formed XML; every sequence flow points at existing nodes; every node except start events has an incoming
flow and every node except end events an outgoing flow; every node sits in exactly one lane; exclusive gateways that split
have a name on each outgoing flow; every node and flow has a diagram shape or edge (so it opens with a layout).
Usage:  python tools/check_bpmn.py process/to_be_intake.bpmn [--xsd xsd]
XSD:    download BPMN20.xsd, Semantic.xsd, BPMNDI.xsd, DC.xsd, DI.xsd from https://www.omg.org/spec/BPMN/20100501/ into ./xsd
"""
import sys
from pathlib import Path

from lxml import etree

NS = {"bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL", "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI"}
NODE_TAGS = ("startEvent", "endEvent", "task", "userTask", "manualTask", "serviceTask", "sendTask", "receiveTask",
             "businessRuleTask", "scriptTask", "exclusiveGateway", "parallelGateway", "intermediateCatchEvent")


def check(path, xsd_dir=None):
    tree = etree.parse(str(path))
    problems = []
    if xsd_dir:
        schema = etree.XMLSchema(etree.parse(str(Path(xsd_dir) / "BPMN20.xsd")))
        if not schema.validate(tree):
            problems += [f"XSD: line {e.line}: {e.message}" for e in schema.error_log]
    root = tree.getroot()
    nodes = {}
    for tag in NODE_TAGS:
        for el in root.iterfind(f".//bpmn:process/bpmn:{tag}", NS):
            nodes[el.get("id")] = (tag, el.get("name") or "")
    flows = {el.get("id"): el for el in root.iterfind(".//bpmn:sequenceFlow", NS)}
    inc = {k: 0 for k in nodes}
    out = {k: [] for k in nodes}
    for fid, el in flows.items():
        s, t = el.get("sourceRef"), el.get("targetRef")
        if s not in nodes or t not in nodes:
            problems.append(f"flow {fid}: points at a missing node ({s} -> {t})")
            continue
        out[s].append(el)
        inc[t] += 1
    for nid, (tag, name) in nodes.items():
        if tag != "startEvent" and inc[nid] == 0:
            problems.append(f"{nid} ({name}): no incoming flow")
        if tag != "endEvent" and not out[nid]:
            problems.append(f"{nid} ({name}): no outgoing flow")
        if tag == "exclusiveGateway" and len(out[nid]) > 1:
            problems += [f"{nid}: outgoing flow {e.get('id')} has no name (label the condition)" for e in out[nid] if not e.get("name")]
    in_lane = [r.text for r in root.iterfind(".//bpmn:lane/bpmn:flowNodeRef", NS)]
    problems += [f"{n}: not in a lane" for n in nodes if in_lane.count(n) == 0]
    problems += [f"{n}: in more than one lane" for n in nodes if in_lane.count(n) > 1]
    drawn = {e.get("bpmnElement") for e in root.iterfind(".//bpmndi:BPMNShape", NS)} | \
            {e.get("bpmnElement") for e in root.iterfind(".//bpmndi:BPMNEdge", NS)}
    problems += [f"{k}: no diagram shape or edge" for k in list(nodes) + list(flows) if k not in drawn]
    lanes = len(root.findall(".//bpmn:lane", NS))
    return problems, f"{len(nodes)} nodes, {len(flows)} flows, {lanes} lanes"


if __name__ == "__main__":
    xsd = sys.argv[sys.argv.index("--xsd") + 1] if "--xsd" in sys.argv else None
    bad = 0
    for p in [a for a in sys.argv[1:] if a.endswith(".bpmn")]:
        probs, summary = check(p, xsd)
        print(f"{'OK  ' if not probs else 'FAIL'} {p}: {summary}" + (" (XSD valid)" if xsd and not probs else ""))
        for q in probs:
            print("   ", q)
        bad += bool(probs)
    sys.exit(1 if bad else 0)
