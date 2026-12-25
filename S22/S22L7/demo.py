"""Ingest every sample (images and the recording) through the API, show the review queue, ask four questions."""
from pathlib import Path

from fastapi.testclient import TestClient

from api import app

c = TestClient(app)
files = sorted(Path("data/images").glob("*.png")) + [Path("data/audio/support_call.wav")]
for p in files:
    r = c.post("/documents", files={"file": (p.name, p.read_bytes())}).json()
    print(f"ingested {r['doc_id']:<32} type={r['type']:<14} status={r.get('status', '-'):<13} fields={r.get('fields', r.get('segments'))}")
print("\nreview queue:")
for item in c.get("/review").json():
    print(f"  {item['doc_id']}: {item['field']} = {item['value']!r} ({item['reason']})")
for q in ["What does the docking station cost per unit?", "Which error did the caller report on the call?", "Who is the shipping label for order SO-1006 addressed to?",
          "What is our parental leave policy?"]:
    r = c.post("/ask", json={"question": q}).json()
    print(f"\nQ: {q}\nA: {r['answer']}")
    for cit in r["citations"]:
        print(f"   [{cit['n']}] {cit['doc_id']} ({cit['modality']}, {cit['locator']}, score {cit['score']})")
