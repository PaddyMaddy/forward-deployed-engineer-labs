"""Characterization (golden-master) tests for a running web app: record what the app does today, then check that a
changed build (upgraded, refactored, re-platformed) still does exactly the same for the same requests.

    python characterize.py record http://127.0.0.1:9901 golden/legacy-java8.json     # against the legacy app (fresh start)
    python characterize.py check  http://127.0.0.1:9902 golden/legacy-java8.json     # against the new build (fresh start)
    python characterize.py check  http://127.0.0.1:9980 golden/legacy-java8.json --cases cases-vets.json   # a subset

Black-box on purpose: it only speaks HTTP, so the same file proves Java 8 -> 21 and Spring Boot 2.7 -> 3.5 -> 4.0 without
touching the code under test. HTML pages are reduced to what a user sees (title, headings, table cells, form errors);
JSON bodies are compared as data with volatile fields (timestamps) removed. Standard library only.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

VOLATILE = {"timestamp", "trace"}          # differ on every run, never part of the contract
CASES = Path(__file__).with_name("cases.json")


class _Visible(HTMLParser):
    """Collects the text a user reads: <title>, <h1>-<h3>, table headers and cells, help-block (form error) spans."""
    KEEP = {"title", "h1", "h2", "h3", "th", "td"}

    def __init__(self) -> None:
        super().__init__()
        self.out: list[str] = []
        self._stack: list[str] = []
        self._buf: list[str] = []

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class") or ""
        if tag in self.KEEP or (tag == "span" and "help-inline" in cls):
            self._flush()
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if self._stack and tag == self._stack[-1]:
            self._flush(tag)
            self._stack.pop()

    def handle_data(self, data):
        if self._stack:
            self._buf.append(data)

    def _flush(self, tag: str | None = None):
        text = " ".join("".join(self._buf).split())
        if tag and (text or tag in ("td", "th")):
            self.out.append(f"{tag}: {text}")
        self._buf = []


def visible(html: str) -> list[str]:
    p = _Visible()
    p.feed(html)
    return p.out


def strip_volatile(obj):
    if isinstance(obj, dict):
        return {k: strip_volatile(v) for k, v in obj.items() if k not in VOLATILE}
    if isinstance(obj, list):
        return [strip_volatile(v) for v in obj]
    return obj


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def call(base: str, case: dict) -> dict:
    data = urllib.parse.urlencode(case["form"]).encode() if case.get("form") else None
    req = urllib.request.Request(base.rstrip("/") + case["path"], data=data, method=case.get("method", "GET"),
                                 headers={"Accept": case.get("accept", "*/*"), **case.get("headers", {})})
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        r = opener.open(req, timeout=15)
        status, headers, body = r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        status, headers, body = e.code, e.headers, e.read()
    ctype = (headers.get("Content-Type") or "").split(";")[0].strip()
    result = {"status": status, "type": ctype}
    if 300 <= status < 400:
        result["location"] = urllib.parse.urlparse(headers.get("Location", "")).path
    elif ctype == "application/json":
        result["json"] = strip_volatile(json.loads(body or b"null"))
    elif ctype == "text/html":
        result["visible"] = visible(body.decode("utf-8", "replace"))
    return result


def record(base: str, golden: Path, cases_file: Path | None = None) -> dict:
    cases = json.loads((cases_file or CASES).read_text())
    out = {c["id"]: call(base, c) for c in cases}
    golden.parent.mkdir(parents=True, exist_ok=True)
    golden.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"recorded {len(out)} cases from {base} -> {golden}")
    return out


def diff(expected: dict, actual: dict) -> list[str]:
    problems = []
    for key in sorted(set(expected) | set(actual)):
        if expected.get(key) != actual.get(key):
            e, a = expected.get(key), actual.get(key)
            if isinstance(e, list) and isinstance(a, list):
                extra = [x for x in a if x not in e][:3]
                missing = [x for x in e if x not in a][:3]
                problems.append(f"{key}: missing {missing} extra {extra}")
            else:
                problems.append(f"{key}: expected {json.dumps(e)[:120]} got {json.dumps(a)[:120]}")
    return problems


def check(base: str, golden: Path, cases_file: Path | None = None) -> int:
    cases = json.loads((cases_file or CASES).read_text())
    expected = json.loads(golden.read_text())
    failed = 0
    for c in cases:
        problems = diff(expected[c["id"]], call(base, c))
        print(f"{'SAME' if not problems else 'DIFF'}  {c['id']:<22} {c.get('method', 'GET'):<4} {c['path']}")
        for p in problems:
            print(f"      {p}")
        failed += bool(problems)
    print(f"{len(cases) - failed}/{len(cases)} cases unchanged")
    return failed


if __name__ == "__main__":
    args = sys.argv[1:]
    cases_file = None
    if "--cases" in args:
        i = args.index("--cases")
        cases_file = Path(args[i + 1])
        del args[i:i + 2]
    if len(args) != 3 or args[0] not in ("record", "check"):
        sys.exit(__doc__)
    mode, base, path = args[0], args[1], Path(args[2])
    if mode == "record":
        record(base, path, cases_file)
    else:
        sys.exit(1 if check(base, path, cases_file) else 0)
