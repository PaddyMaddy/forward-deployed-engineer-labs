"""make_bpmn.py: turn a small JSON process definition into BPMN 2.0 XML with diagram layout.

The output opens in bpmn.io (demo.bpmn.io), Camunda Modeler and other BPMN 2.0 tools. Edit the JSON and run again,
or open the .bpmn file in the modeler and keep editing there.

Usage:  python tools/make_bpmn.py process/to_be_intake.json process/to_be_intake.bpmn
JSON:   {"id", "name", "lanes": [{"id", "name"}], "nodes": [{"id", "type", "name", "lane", "col", "dy"?}],
         "flows": [{"id", "from", "to", "name"?}]}
Types:  startEvent, endEvent, task, userTask, manualTask, serviceTask, sendTask, receiveTask, businessRuleTask,
        scriptTask, exclusiveGateway, parallelGateway, intermediateCatchEvent (with "event": "message" | "timer")
"""
import json
import sys
from xml.sax.saxutils import quoteattr

SIZES = {"startEvent": (36, 36), "endEvent": (36, 36), "intermediateCatchEvent": (36, 36),
         "exclusiveGateway": (50, 50), "parallelGateway": (50, 50)}
TASK = (120, 80)
LANE_H, LABEL_W, COL_W, X0, Y0 = 180, 30, 170, 40, 40


def layout(d):
    lanes = {l["id"]: i for i, l in enumerate(d["lanes"])}
    box = {}
    for n in d["nodes"]:
        w, h = SIZES.get(n["type"], TASK)
        cx = X0 + LABEL_W + 30 + n["col"] * COL_W + COL_W // 2
        cy = Y0 + lanes[n["lane"]] * LANE_H + LANE_H // 2 + n.get("dy", 0)
        box[n["id"]] = (cx - w // 2, cy - h // 2, w, h)
    width = LABEL_W + 60 + (max(n["col"] for n in d["nodes"]) + 1) * COL_W
    return lanes, box, width


def first_route(s, t, lane_s, lane_t, lane_bottom):
    """The plain route: straight, one bend or a loop under the lane. It may pass through other shapes."""
    sx, sy, sw, sh = s
    tx, ty, tw, th = t
    scx, scy, tcx, tcy = sx + sw // 2, sy + sh // 2, tx + tw // 2, ty + th // 2
    if lane_s == lane_t:
        if tx >= sx + sw:                                   # forward in the same lane
            if scy == tcy:
                return [(sx + sw, scy), (tx, tcy)]
            mx = (sx + sw + tx) // 2
            return [(sx + sw, scy), (mx, scy), (mx, tcy), (tx, tcy)]
        low = lane_bottom - 14                              # loop back under the lane
        return [(scx, sy + sh), (scx, low), (tcx, low), (tcx, ty + th)]
    down = lane_t > lane_s
    if abs(tcx - scx) < 2:                                  # same column, other lane
        return [(scx, sy + sh if down else sy), (tcx, ty if down else ty + th)]
    if tcx > scx:
        return [(sx + sw, scy), (tcx, scy), (tcx, ty if down else ty + th)]
    return [(sx, scy), (tcx, scy), (tcx, ty if down else ty + th)]


def crosses(pts, others, m=4):
    """How many times the route passes through a shape it does not start or end at."""
    n = 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        for bx, by, bw, bh in others:
            if min(x1, x2) < bx + bw - m and max(x1, x2) > bx + m and min(y1, y2) < by + bh - m and max(y1, y2) > by + m:
                n += 1
    return n


def overlaps(pts, drawn):
    """How many segments run along a line already drawn for another flow (same x or same y, sharing a stretch)."""
    n = 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        for (u1, v1), (u2, v2) in drawn:
            if x1 == x2 == u1 == u2 and min(max(y1, y2), max(v1, v2)) - max(min(y1, y2), min(v1, v2)) > 2:
                n += 1
            elif y1 == y2 == v1 == v2 and min(max(x1, x2), max(u1, u2)) - max(min(x1, x2), min(u1, u2)) > 2:
                n += 1
    return n


def waypoints(s, t, lane_s, lane_t, lane_bottom, others=(), drawn=()):
    """The plain route when it is clear; otherwise the first other orthogonal route that passes through no shape,
    so that the map a learner opens in a modeler has no line running through a task, gateway or event."""
    plain = first_route(s, t, lane_s, lane_t, lane_bottom)
    if not crosses(plain, others):
        return plain
    sx, sy, sw, sh = s
    tx, ty, tw, th = t
    scx, scy, tcx, tcy = sx + sw // 2, sy + sh // 2, tx + tw // 2, ty + th // 2
    gap = (COL_W - TASK[0]) // 2                            # free space between two columns
    s_side = sx + sw if tcx >= scx else sx                  # leave s on the side that faces t
    t_side = tx if tcx >= scx else tx + tw                  # and enter t from the side that faces s
    s_edge = sy + sh if tcy > scy else sy                   # or leave s from top or bottom
    t_edge = ty if tcy > scy else ty + th
    lanes_y = [lane_bottom - LANE_H + 14, lane_bottom - 14, Y0 + lane_t * LANE_H + 14, Y0 + (lane_t + 1) * LANE_H - 14]
    cand = [
        [(scx, s_edge), (scx, tcy), (t_side, tcy)],                                     # down or up first, then across
        [(s_side, scy), (tcx, scy), (tcx, t_edge)],                                     # across first, then down or up
    ]
    for gx in (tx - gap, tx + tw + gap, sx - gap, sx + sw + gap,                       # through the gap beside a column
               tx - gap // 2, tx + tw + gap // 2, sx - gap // 2, sx + sw + gap // 2):
        cand.append([(sx + sw if gx > scx else sx, scy), (gx, scy), (gx, tcy), (tx if gx < tcx else tx + tw, tcy)])
    for gy in lanes_y:                                                                  # along a lane edge
        cand.append([(scx, sy + sh if gy > scy else sy), (scx, gy), (tcx, gy), (tcx, ty + th if gy > tcy else ty)])
        for gx in (tx - gap, tx + tw + gap):
            cand.append([(scx, sy + sh if gy > scy else sy), (scx, gy), (gx, gy), (gx, tcy), (tx if gx < tx else tx + tw, tcy)])

    def cost(p):                                    # shapes crossed, the line running back through its own ends, lines on lines
        return (crosses(p, others), crosses(p[1:], [s]) + crosses(p[:-1], [t]), overlaps(p, drawn), len(p))
    best = min(cand, key=cost)
    return best if cost(best) < cost(plain) else plain


def route_all(d, lanes, box, nodes):
    """Every flow's waypoints: the plain route where it passes through no shape, else a clear route that also keeps
    off the lines of flows it shares no end with."""
    args, routes = {}, {}
    for fl in d["flows"]:
        ls, lt = lanes[nodes[fl["from"]]["lane"]], lanes[nodes[fl["to"]]["lane"]]
        args[fl["id"]] = (box[fl["from"]], box[fl["to"]], ls, lt, Y0 + (ls + 1) * LANE_H)
        routes[fl["id"]] = first_route(*args[fl["id"]])
    for fl in d["flows"]:
        others = [b for k, b in box.items() if k not in (fl["from"], fl["to"])]
        if crosses(routes[fl["id"]], others):
            drawn = [seg for g in d["flows"] if g["from"] != fl["from"] and g["to"] != fl["to"] and g["id"] != fl["id"]
                     for seg in zip(routes[g["id"]], routes[g["id"]][1:])]
            routes[fl["id"]] = waypoints(*args[fl["id"]], others, drawn)
    return routes


def build(d):
    pid = d["id"]
    lanes, box, width = layout(d)
    nodes = {n["id"]: n for n in d["nodes"]}
    inc = {k: [] for k in nodes}
    out = {k: [] for k in nodes}
    for fl in d["flows"]:
        out[fl["from"]].append(fl["id"])
        inc[fl["to"]].append(fl["id"])
    a = quoteattr
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
         'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
         'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
         f'id="Definitions_{pid}" targetNamespace="https://paddymaddy.com/bpmn/{pid}" exporter="make_bpmn.py" exporterVersion="1.0">',
         f'  <bpmn:collaboration id="Collaboration_{pid}">',
         f'    <bpmn:participant id="Pool_{pid}" name={a(d["name"])} processRef="Process_{pid}" />',
         '  </bpmn:collaboration>',
         f'  <bpmn:process id="Process_{pid}" name={a(d["name"])} isExecutable="false">',
         f'    <bpmn:laneSet id="LaneSet_{pid}">']
    for l in d["lanes"]:
        x.append(f'      <bpmn:lane id="{l["id"]}" name={a(l["name"])}>')
        x += [f'        <bpmn:flowNodeRef>{n["id"]}</bpmn:flowNodeRef>' for n in d["nodes"] if n["lane"] == l["id"]]
        x.append('      </bpmn:lane>')
    x.append('    </bpmn:laneSet>')
    for n in d["nodes"]:
        t = n["type"]
        x.append(f'    <bpmn:{t} id="{n["id"]}" name={a(n["name"])}>')
        if n.get("doc"):
            x.append(f'      <bpmn:documentation>{n["doc"]}</bpmn:documentation>')
        x += [f'      <bpmn:incoming>{i}</bpmn:incoming>' for i in inc[n["id"]]]
        x += [f'      <bpmn:outgoing>{o}</bpmn:outgoing>' for o in out[n["id"]]]
        if t == "intermediateCatchEvent":
            kind = n.get("event", "message")
            x.append(f'      <bpmn:{kind}EventDefinition id="{n["id"]}_def" />')
        x.append(f'    </bpmn:{t}>')
    for fl in d["flows"]:
        name = f' name={a(fl["name"])}' if fl.get("name") else ""
        x.append(f'    <bpmn:sequenceFlow id="{fl["id"]}"{name} sourceRef="{fl["from"]}" targetRef="{fl["to"]}" />')
    x += ['  </bpmn:process>', f'  <bpmndi:BPMNDiagram id="Diagram_{pid}">',
          f'    <bpmndi:BPMNPlane id="Plane_{pid}" bpmnElement="Collaboration_{pid}">',
          f'      <bpmndi:BPMNShape id="Pool_{pid}_di" bpmnElement="Pool_{pid}" isHorizontal="true">',
          f'        <dc:Bounds x="{X0}" y="{Y0}" width="{width}" height="{LANE_H * len(d["lanes"])}" />',
          '      </bpmndi:BPMNShape>']
    for i, l in enumerate(d["lanes"]):
        x += [f'      <bpmndi:BPMNShape id="{l["id"]}_di" bpmnElement="{l["id"]}" isHorizontal="true">',
              f'        <dc:Bounds x="{X0 + LABEL_W}" y="{Y0 + i * LANE_H}" width="{width - LABEL_W}" height="{LANE_H}" />',
              '      </bpmndi:BPMNShape>']
    for n in d["nodes"]:
        bx, by, bw, bh = box[n["id"]]
        marker = ' isMarkerVisible="true"' if n["type"] == "exclusiveGateway" else ""
        x += [f'      <bpmndi:BPMNShape id="{n["id"]}_di" bpmnElement="{n["id"]}"{marker}>',
              f'        <dc:Bounds x="{bx}" y="{by}" width="{bw}" height="{bh}" />',
              '      </bpmndi:BPMNShape>']
    routes = route_all(d, lanes, box, nodes)
    for fl in d["flows"]:
        pts = routes[fl["id"]]
        x.append(f'      <bpmndi:BPMNEdge id="{fl["id"]}_di" bpmnElement="{fl["id"]}">')
        x += [f'        <di:waypoint x="{px}" y="{py}" />' for px, py in pts]
        x.append('      </bpmndi:BPMNEdge>')
    x += ['    </bpmndi:BPMNPlane>', '  </bpmndi:BPMNDiagram>', '</bpmn:definitions>']
    return "\n".join(x) + "\n"


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as fh:
        xml = build(json.load(fh))
    with open(dst, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(xml)
    print(f"wrote {dst}")
