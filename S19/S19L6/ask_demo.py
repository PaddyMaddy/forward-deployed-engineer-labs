"""Ask the same questions as three different people (in-process, no server needed) and print the answers."""
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)
CASES = [("paddy@paddymaddy.com", "How many days of annual leave do I get?"),
         ("maddy@paddymaddy.com", "What is the salary band for a senior engineer?"),
         ("paddy@paddymaddy.com", "What is the salary band for a senior engineer?"),
         ("contractor@example.com", "When is the general ledger locked at month end?"),
         ("maddy@paddymaddy.com", "When is the general ledger locked at month end?"),
         ("paddy@paddymaddy.com", "What is the office wifi password?")]
for user, q in CASES:
    r = client.post("/ask", headers={"X-User": user}, json={"question": q}).json()
    print(f"{user} asks: {q}")
    print("   ", r["answer"])
    for s in r["sources"]:
        print(f"    [{s['n']}] {s['doc_id']} {s['title']} (updated {s['updated']}, {s['chunk_id']}, relevance {s['relevance']})")
