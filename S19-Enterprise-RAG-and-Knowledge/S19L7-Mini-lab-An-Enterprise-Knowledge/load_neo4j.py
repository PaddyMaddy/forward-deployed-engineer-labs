"""Load data/graph/org.json into Neo4j with MERGE (safe to run twice). Prints the Cypher with --dry-run."""
import json
import os
import sys
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "data" / "graph" / "org.json").read_text(encoding="utf-8"))
LABELS = {"Person", "Team", "System", "Policy"}
RELS = {"MEMBER_OF", "ON_CALL_FOR", "OWNS", "DEPENDS_ON", "GOVERNS", "OWNS_POLICY"}


def statements():
    for label in sorted(LABELS):          # labels and types cannot be parameters: they come from the allowlists above
        yield f"CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS FOR (n:{label}) REQUIRE n.id IS UNIQUE", {}
    for n in DATA["nodes"]:
        assert n["label"] in LABELS
        props = {k: v for k, v in n.items() if k not in ("id", "label")}
        yield f"MERGE (n:{n['label']} {{id: $id}}) SET n += $props", {"id": n["id"], "props": props}
    for a, rel, b in DATA["edges"]:
        assert rel in RELS
        yield f"MATCH (a {{id: $a}}), (b {{id: $b}}) MERGE (a)-[:{rel}]->(b)", {"a": a, "b": b}


if __name__ == "__main__":
    if "--dry-run" in sys.argv:
        for q, p in statements():
            print(q, p if p else "")
        sys.exit()
    from neo4j import GraphDatabase
    with GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"])) as driver:
        for q, p in statements():
            driver.execute_query(q, p, database_="neo4j")
    print(f"loaded {len(DATA['nodes'])} nodes and {len(DATA['edges'])} relationships")
