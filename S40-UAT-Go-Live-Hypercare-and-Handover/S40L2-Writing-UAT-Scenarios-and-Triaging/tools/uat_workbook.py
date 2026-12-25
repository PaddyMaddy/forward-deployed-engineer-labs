"""uat_workbook.py: build the test management sheet (out/uat_workbook.xlsx) from the CSVs: Scenarios, Cycle 1, Cycle 2,
Defects and a Summary with live COUNTIF formulas, drop-down lists for Status and Severity, colors, filters, frozen headers.
Usage:  python tools/uat_workbook.py uat out/uat_workbook.xlsx
"""
import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

GREEN, RED, AMBER, GREY = (PatternFill("solid", fgColor=c) for c in ("C6EFCE", "FFC7CE", "FFEB9C", "D9D9D9"))


def sheet(wb, title, path):
    ws = wb.create_sheet(title)
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.reader(fh):
            ws.append(row)
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def build(folder, out):
    folder = Path(folder)
    wb = Workbook()
    wb.remove(wb.active)
    sheet(wb, "Scenarios", folder / "uat_scenarios.csv")
    for n in (1, 2):
        ws = sheet(wb, f"Cycle {n}", folder / f"results_cycle{n}.csv")
        dv = DataValidation(type="list", formula1='"Pass,Fail,Blocked,Not run"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"D2:D{ws.max_row}")
        for value, fill in (("Pass", GREEN), ("Fail", RED), ("Blocked", AMBER), ("Not run", GREY)):
            ws.conditional_formatting.add(f"D2:D{ws.max_row}", CellIsRule(operator="equal", formula=[f'"{value}"'], fill=fill))
    ws = sheet(wb, "Defects", folder / "defects.csv")
    for col, values in (("D", "S1,S2,S3,S4"), ("E", "P1,P2,P3"), ("F", "New,Open,Fixed,Retest,Closed,Deferred,Rejected")):
        dv = DataValidation(type="list", formula1=f'"{values}"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{col}2:{col}{ws.max_row + 50}")
    s = wb.create_sheet("Summary", 0)
    s.append(["Measure", "Cycle 1", "Cycle 2"])
    for status in ("Pass", "Fail", "Blocked", "Not run"):
        s.append([status, f"=COUNTIF('Cycle 1'!D:D,\"{status}\")", f"=COUNTIF('Cycle 2'!D:D,\"{status}\")"])
    s.append(["Pass rate", "=B2/SUM(B2:B5)", "=C2/SUM(C2:C5)"])
    for sev in ("S1", "S2", "S3", "S4"):
        s.append([f"Open {sev}", "", f'=COUNTIFS(Defects!D:D,"{sev}",Defects!F:F,"<>Closed",Defects!F:F,"<>Deferred")'])
    s["B6"].number_format = s["C6"].number_format = "0.0%"
    for c in s[1]:
        c.font = Font(bold=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    return out


if __name__ == "__main__":
    print("wrote", build(sys.argv[1], sys.argv[2]))
