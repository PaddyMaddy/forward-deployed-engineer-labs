import json
import time

import httpx


def sse_events(url):
    events, current = [], {}
    with httpx.stream("GET", url, timeout=30) as resp:
        assert resp.headers["content-type"].startswith("text/event-stream")
        for line in resp.iter_lines():
            if line.startswith("event:"):
                current["event"] = line[6:].strip()
            elif line.startswith("data:"):
                current["data"] = json.loads(line[5:])
            elif line == "" and current:
                events.append(current)
                current = {}
    return events


def wait_for(predicate, seconds=5.0):
    end = time.time() + seconds
    while time.time() < end:
        if predicate():
            return True
        time.sleep(0.05)
    return False


def test_background_task_runs_after_the_response(base_url, r):
    resp = httpx.post(f"{base_url}/v1/tickets", json={"title": "VPN drops every 10 minutes", "requester": "paddy@paddymaddy.com"})
    assert resp.status_code == 201
    tid = resp.json()["id"]
    assert wait_for(lambda: any(f"New ticket {tid} " in n for n in r.lrange("notifications", 0, -1)))


def test_report_job_end_to_end(base_url):
    resp = httpx.post(f"{base_url}/v1/reports", json={"status": "open"})
    assert resp.status_code == 202 and resp.headers["location"].startswith("/v1/jobs/")
    job_id = resp.json()["job_id"]
    events = sse_events(f"{base_url}/v1/jobs/{job_id}/events")
    progress = [e["data"]["progress"] for e in events if e["event"] == "progress"]
    assert progress == sorted(progress) and progress[-1] == 100 and events[-1] == {"event": "end", "data": {"status": "done"}}
    csv_resp = httpx.get(f"{base_url}/v1/reports/{job_id}.csv")
    lines = csv_resp.text.splitlines()
    assert csv_resp.headers["content-disposition"] == f'attachment; filename="tickets-{job_id}.csv"'
    assert lines[0] == "ticket_id,category,priority,status" and len(lines) == 61 and all(l.endswith(",open") for l in lines[1:])


def test_failing_job_is_retried_then_dead_lettered(base_url, r):
    job_id = httpx.post(f"{base_url}/v1/reports", json={"fail": True, "step_delay_s": 0}).json()["job_id"]
    assert wait_for(lambda: httpx.get(f"{base_url}/v1/jobs/{job_id}").json()["status"] == "failed", 10)
    job = httpx.get(f"{base_url}/v1/jobs/{job_id}").json()
    assert job["attempts"] == "3" and job["error"] == "report source unavailable" and job_id in r.lrange("jobs:dead", 0, -1)


def test_streaming_export(base_url):
    chunks = 0
    with httpx.stream("GET", f"{base_url}/v1/tickets/export.csv?rows=5000") as resp:
        body = ""
        for chunk in resp.iter_text():
            chunks += 1
            body += chunk
    assert body.count("\n") == 5001 and chunks > 1


def test_not_found_paths(base_url):
    assert httpx.get(f"{base_url}/v1/jobs/nope").status_code == 404
    assert httpx.get(f"{base_url}/v1/reports/nope.csv").status_code == 404
