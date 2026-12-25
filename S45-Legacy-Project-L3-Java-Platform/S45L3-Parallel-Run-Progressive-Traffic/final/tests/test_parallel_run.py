"""parallel_run.py: the comparison rules, and a live run with two tiny local apps (ports 9921-9923)."""
import json
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import parallel_run as pr

VETS = {"vetList": [{"id": 2, "firstName": "Helen", "lastName": "Leary", "specialties": [{"id": 1, "name": "radiology", "new": False}]}]}


def app(payload, seen):
    class H(BaseHTTPRequestHandler):
        def _reply(self):
            seen.append((self.command, self.path))
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        do_GET = do_POST = _reply

        def log_message(self, *a):
            pass
    return H


def test_compare_rules():
    same = json.dumps(VETS).encode()
    assert pr.compare(200, "application/json", same, 200, "application/json;charset=UTF-8", same) == (True, "same")
    drift = json.dumps(VETS).replace("radiology", "Radiology").encode()
    ok, why = pr.compare(200, "application/json", same, 200, "application/json", drift)
    assert not ok and why.startswith("$.vetList[0].specialties[0].name")
    assert pr.compare(200, "application/json", same, 500, "application/json", same) == (False, "status 200 vs 500")
    with_time = json.dumps({**VETS, "timestamp": "x"}).encode()
    assert pr.compare(200, "application/json", same, 200, "application/json", with_time)[0]


def test_live_shadow_run(tmp_path, monkeypatch):
    seen_p, seen_c = [], []
    servers = [ThreadingHTTPServer(("127.0.0.1", 9921), app(VETS, seen_p)), ThreadingHTTPServer(("127.0.0.1", 9922), app(VETS, seen_c))]
    monkeypatch.setattr(pr, "PRIMARY", "http://127.0.0.1:9921")
    monkeypatch.setattr(pr, "CANDIDATE", "http://127.0.0.1:9922")
    monkeypatch.setattr(pr, "REPORT", str(tmp_path / "report.jsonl"))
    servers.append(pr.serve(9923))
    for s in servers:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        for _ in range(5):
            body = json.loads(urllib.request.urlopen("http://127.0.0.1:9923/vets").read())
            assert body == VETS                                   # the client gets the primary's answer
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:9923/owners/new", data=b"x=1", method="POST")).read()
        time.sleep(0.5)
        stats = json.loads(urllib.request.urlopen("http://127.0.0.1:9923/__parallel/stats").read())
        assert stats["compared"] == 5 and stats["same"] == 5 and stats["mismatch_rate"] == 0.0
        assert ("POST", "/owners/new") in seen_p and ("POST", "/owners/new") not in seen_c   # writes are never mirrored
        assert len((tmp_path / "report.jsonl").read_text().splitlines()) == 5
    finally:
        for s in servers:
            s.shutdown()
            s.server_close()
