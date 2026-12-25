"""make_drawio.py: build an editable draw.io (diagrams.net) file from a small JSON layout.

Columns become layer containers, bands become full-width containers under them, items become boxes with their
component id, edges become orthogonal connectors. Open the .drawio file in draw.io desktop or app.diagrams.net and
move things around; the ids stay the same, so tools/check_hld.py can still match the diagram with the HLD.
Usage:  python tools/make_drawio.py diagrams/hld_layout.json diagrams/claimpilot_hld.drawio
"""
import json
import sys
from xml.sax.saxutils import quoteattr

COL_W, GAP, ITEM_H, HEAD = 200, 30, 50, 34


def cid(component_id):
    return component_id.replace("-", "")


def build(d):
    a = quoteattr
    cells = ['<mxCell id="0" />', '<mxCell id="1" parent="0" />']
    tallest = max(len(c["items"]) for c in d["columns"])
    col_h = HEAD + tallest * (ITEM_H + 16) + 16
    for i, col in enumerate(d["columns"]):
        x = 20 + i * (COL_W + GAP)
        cells.append(f'<mxCell id="{col["id"]}" value={a(col["name"])} style="swimlane;rounded=1;whiteSpace=wrap;html=1;startSize={HEAD};'
                     f'fillColor={col["fill"]};fontStyle=1;" vertex="1" parent="1"><mxGeometry x="{x}" y="60" width="{COL_W}" height="{col_h}" as="geometry" /></mxCell>')
        for j, (iid, name) in enumerate(col["items"]):
            dashed = "dashed=1;" if "phase 2" in name else ""
            cells.append(f'<mxCell id="{cid(iid)}" value={a(iid + " " + name)} style="rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;{dashed}" '
                         f'vertex="1" parent="{col["id"]}"><mxGeometry x="12" y="{HEAD + 14 + j * (ITEM_H + 16)}" width="{COL_W - 24}" height="{ITEM_H}" as="geometry" /></mxCell>')
    width = len(d["columns"]) * (COL_W + GAP) - GAP
    y = 60 + col_h + 30
    for band in d["bands"]:
        cells.append(f'<mxCell id="{band["id"]}" value={a(band["name"])} style="swimlane;horizontal=0;rounded=1;whiteSpace=wrap;html=1;startSize={HEAD};'
                     f'fillColor={band["fill"]};fontStyle=1;" vertex="1" parent="1"><mxGeometry x="20" y="{y}" width="{width}" height="80" as="geometry" /></mxCell>')
        w = (width - HEAD - 20) // len(band["items"]) - 12
        for j, (iid, name) in enumerate(band["items"]):
            cells.append(f'<mxCell id="{cid(iid)}" value={a(iid + " " + name)} style="rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;" vertex="1" '
                         f'parent="{band["id"]}"><mxGeometry x="{HEAD + 12 + j * (w + 12)}" y="15" width="{w}" height="{ITEM_H}" as="geometry" /></mxCell>')
        y += 100
    for k, (s, t, label) in enumerate(d["edges"], 1):
        cells.append(f'<mxCell id="E{k}" value={a(label)} style="edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;fontSize=10;" '
                     f'edge="1" parent="1" source="{cid(s)}" target="{cid(t)}"><mxGeometry relative="1" as="geometry" /></mxCell>')
    body = "\n        ".join(cells)
    return ('<mxfile host="make_drawio.py" type="device">\n'
            f'  <diagram id="hld" name={a(d["title"])}>\n'
            f'    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{width + 40}" pageHeight="{y + 20}" math="0" shadow="0">\n'
            '      <root>\n        ' + body + '\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fh:
        xml = build(json.load(fh))
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as fh:
        fh.write(xml)
    print(f"wrote {sys.argv[2]}")
