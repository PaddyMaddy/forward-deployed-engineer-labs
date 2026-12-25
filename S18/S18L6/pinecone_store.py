"""Pinecone (managed, serverless) with our own 384-dimension vectors. Needs a Pinecone account and PINECONE_API_KEY.
SDK v10: a classic vector index is created with pc.create_index(...), which v10 keeps as deprecated shorthand while it
introduces document indexes (pc.indexes.create(schema=...)); check the SDK reference for your version."""
import os

from pinecone import Pinecone, ServerlessSpec

from common import embed, load_kb

pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
NAME = "paddymaddy-kb"
if NAME not in [i.name for i in pc.indexes.list()]:
    pc.create_index(name=NAME, dimension=384, metric="cosine", spec=ServerlessSpec(cloud="aws", region="us-east-1"))
idx = pc.index(NAME)
docs = load_kb()
idx.upsert(vectors=[(d["id"], v.tolist(), {"title": d["title"], "text": d["text"]}) for d, v in zip(docs, embed([f"{d['title']}. {d['text']}" for d in docs]))],
           namespace="kb")
res = idx.query(vector=embed(["my vpn keeps disconnecting all the time"])[0].tolist(), top_k=3, namespace="kb", include_metadata=True)
for m in res.matches:
    print(m.id, round(m.score, 3), m.metadata["title"])
