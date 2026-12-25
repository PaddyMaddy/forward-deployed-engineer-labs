"""xlsx_eval.py: evaluate the simple formulas in a workbook (cell references, ranges, + - * / ^, SUM, MIN, MAX)
so a test can prove that the spreadsheet gives the same numbers as the Python model, without Excel."""
import re

REF = re.compile(r"(?:'?([A-Za-z]+)'?!)?\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?")


def _flat(args):
    out = []
    for x in args:
        out.extend(_flat(x) if isinstance(x, list) else [x])
    return out


class Evaluator:
    def __init__(self, wb):
        self.wb, self.cache = wb, {}

    def value(self, sheet, cell):
        key = (sheet, cell)
        if key not in self.cache:
            v = self.wb[sheet][cell].value
            if isinstance(v, str) and v.startswith("="):
                v = self._eval(sheet, v[1:])
            self.cache[key] = 0 if v is None else v
        return self.cache[key]

    def _eval(self, sheet, expr):
        def ref(m):
            sh = m.group(1) or sheet
            if m.group(4):
                return "[" + ",".join(f"V('{sh}','{m.group(2)}{r}')" for r in range(int(m.group(3)), int(m.group(5)) + 1)) + "]"
            return f"V('{sh}','{m.group(2)}{m.group(3)}')"
        py = REF.sub(ref, expr).replace("^", "**")
        env = {"V": self.value, "SUM": lambda *a: sum(_flat(a)), "MIN": lambda *a: min(_flat(a)), "MAX": lambda *a: max(_flat(a))}
        return eval(py, {"__builtins__": {}}, env)  # noqa: S307 - only our own generated formulas
