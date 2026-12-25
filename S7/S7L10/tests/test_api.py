AS_OF = "as_of=2026-11-30T00:00:00Z"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_backlog_and_cache(client):
    first = client.get(f"/kpis/backlog?{AS_OF}")
    second = client.get(f"/kpis/backlog?{AS_OF}")
    assert first.json() == [
        {"priority": "P1", "open_tickets": 2, "avg_age_hours": "75.2"},
        {"priority": "P2", "open_tickets": 1, "avg_age_hours": "63.0"},
        {"priority": "P3", "open_tickets": 2, "avg_age_hours": "50.0"},
        {"priority": "P4", "open_tickets": 1, "avg_age_hours": "32.8"}]
    assert (first.headers["X-Cache"], second.headers["X-Cache"]) == ("MISS", "HIT")
    assert second.json() == first.json()


def test_sla_by_team(client):
    rows = client.get(f"/kpis/sla?{AS_OF}&days=30").json()
    assert [(r["team"], r["tickets"], r["breached"], r["breach_pct"]) for r in rows] == [
        ("End-User Computing", 4, 3, "75.0"), ("Unassigned", 2, 1, "50.0"), ("Identity and Access", 4, 1, "25.0"),
        ("Network Operations", 5, 1, "20.0"), ("Service Desk", 5, 1, "20.0")]


def test_mttr_and_top_customers(client):
    mttr = client.get("/kpis/mttr").json()
    assert [(r["category"], r["mttr_hours"]) for r in mttr][:2] == [("general", "94.0"), ("hardware", "53.9")]
    top = client.get(f"/customers/top?{AS_OF}&days=30&limit=3").json()
    assert [(r["name"], r["rank"]) for r in top] == [("Acme Retail (sample)", 1), ("Lone Star Foods (sample)", 1), ("Blue Harbor Bank (sample)", 3)]


def test_validation(client):
    assert client.get("/kpis/sla?days=0").status_code == 422
    assert client.get("/customers/top?limit=500").status_code == 422


def test_openapi_lists_every_endpoint(client):
    paths = set(client.get("/openapi.json").json()["paths"])
    assert paths == {"/health", "/kpis/backlog", "/kpis/sla", "/kpis/mttr", "/customers/top"}
