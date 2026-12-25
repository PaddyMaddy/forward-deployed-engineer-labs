"""characterize.py against a tiny local app (standard library, port 9911): record, check, and catch a change."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import characterize

PAGES = {"/": ("text/html", "<html><title>Clinic</title><h2>Welcome</h2></html>"),
         "/vets": ("application/json", json.dumps({"vetList": [{"id": 1, "firstName": "Jordan"}], "timestamp": "now"}))}


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        ctype, body = PAGES[self.path]
        self.send_response(200)
        self.send_header("Content-Type", ctype + ";charset=UTF-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass


def test_record_then_check_then_detect_change(tmp_path, monkeypatch, capsys):
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps([{"id": "home", "path": "/"}, {"id": "vets", "path": "/vets"}]))
    monkeypatch.setattr(characterize, "CASES", cases)
    srv = ThreadingHTTPServer(("127.0.0.1", 9911), App)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        golden = tmp_path / "golden.json"
        rec = characterize.record("http://127.0.0.1:9911", golden)
        assert rec["home"]["visible"] == ["title: Clinic", "h2: Welcome"]
        assert "timestamp" not in rec["vets"]["json"]                 # volatile field dropped
        assert characterize.check("http://127.0.0.1:9911", golden) == 0
        PAGES["/"] = ("text/html", "<html><title>Clinic</title><h2>Hello</h2></html>")
        assert characterize.check("http://127.0.0.1:9911", golden) == 1
        assert "DIFF  home" in capsys.readouterr().out
    finally:
        srv.shutdown()


def test_visible_text_keeps_cells_and_form_errors():
    html = '<table><tr><th>Name</th></tr><tr><td> Helen  Leary </td><td></td></tr></table><span class="help-inline">must not be empty</span>'
    assert characterize.visible(html) == ["th: Name", "td: Helen Leary", "td: ", "span: must not be empty"]


def test_golden_file_matches_the_cases():
    golden = json.loads((characterize.CASES.parent / "golden" / "legacy-java8.json").read_text())
    ids = [c["id"] for c in json.loads(characterize.CASES.read_text())]
    assert list(golden) == ids
    assert golden["vets-json"]["json"]["vetList"][2]["specialties"][0]["name"] == "dentistry"
