"""Two interchangeable graph stores with the same three queries:
Neo4jStore runs the Cypher in queries.cypher on a Neo4j server; LocalGraph answers the same questions in Python
from data/graph/org.json so the tests and the offline run need no server."""
from __future__ import annotations

import json
import os
from pathlib import Path

HERE = Path(__file__).parent
QUERIES = {block.split("\n", 1)[0].strip("/ ").split(":")[0]: block.split("\n", 1)[1].strip().rstrip(";")
           for block in (HERE / "queries.cypher").read_text().split("\n\n")[1:]}


class LocalGraph:
    def __init__(self, path: Path = HERE / "data" / "graph" / "org.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        self.nodes = {n["id"]: n for n in data["nodes"]}
        self.edges = [tuple(e) for e in data["edges"]]

    def _out(self, src, rel):
        return [b for a, r, b in self.edges if a == src and r == rel]

    def _in(self, dst, rel):
        return [a for a, r, b in self.edges if b == dst and r == rel]

    def on_call_for_policy(self, policy_id: str) -> list[dict]:
        return [{"policy": policy_id, "system": s, "team": t, "on_call": p}
                for s in self._out(policy_id, "GOVERNS") for t in self._in(s, "OWNS") for p in self._in(t, "ON_CALL_FOR")]

    def dependents_of(self, system: str, depth: int = 3) -> list[dict]:
        found, frontier = set(), {system}
        for _ in range(depth):
            frontier = {a for s in frontier for a in self._in(s, "DEPENDS_ON")} - found
            found |= frontier
        return [{"affected": s} for s in sorted(found)]

    def policies_owned_by(self, person: str) -> list[dict]:
        return [{"policy": p, "title": self.nodes[p]["title"]} for p in sorted(self._out(person, "OWNS_POLICY"))]


class Neo4jStore:
    """Needs a running Neo4j (Desktop, Docker image neo4j:2026.10 or AuraDB Free) and NEO4J_URI / NEO4J_USER / NEO4J_PASSWORD."""

    def __init__(self):
        from neo4j import GraphDatabase
        self.driver = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))

    def _run(self, name: str, **params) -> list[dict]:
        from neo4j import RoutingControl
        records, _, _ = self.driver.execute_query(QUERIES[name], params, database_="neo4j", routing_=RoutingControl.READ)
        return [r.data() for r in records]

    def on_call_for_policy(self, policy_id: str) -> list[dict]:
        return self._run("on_call_for_policy", policy_id=policy_id)

    def dependents_of(self, system: str) -> list[dict]:
        return self._run("dependents_of", system=system)

    def policies_owned_by(self, person: str) -> list[dict]:
        return self._run("policies_owned_by", person=person)


def get_graph():
    return Neo4jStore() if os.getenv("NEO4J_URI") else LocalGraph()
