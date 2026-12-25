"""A RAG pipeline with LlamaIndex: load the knowledge base, embed it locally, retrieve with vector + BM25 fused
(reciprocal rank), then answer with citations. The answer step uses an LLM when a key is set; otherwise an
extractive answer (the best supporting sentences, quoted with their article number) keeps it runnable offline."""
from __future__ import annotations

import os
import re
import sys

import numpy as np
from llama_index.core import Document, Settings, VectorStoreIndex
from llama_index.core.llms import MockLLM
from llama_index.core.retrievers import QueryFusionRetriever
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.retrievers.bm25 import BM25Retriever

from common import EMBED_MODEL, embed, load_kb

PROMPT = ("Answer the question using ONLY the context. Cite the article number in brackets after each fact, e.g. [KB0010001]. "
          "If the context does not contain the answer, say you don't know.\n\nContext:\n{context}\n\nQuestion: {question}")


def build():
    Settings.embed_model = HuggingFaceEmbedding(model_name=EMBED_MODEL, device="cpu")
    Settings.llm = MockLLM()                       # no hidden calls to a paid default LLM
    docs = [Document(text=f"{d['title']}. {d['text']}", metadata={"kb": d["id"], "title": d["title"]}, doc_id=d["id"]) for d in load_kb()]
    index = VectorStoreIndex.from_documents(docs)
    vector = index.as_retriever(similarity_top_k=3)
    bm25 = BM25Retriever.from_defaults(docstore=index.docstore, similarity_top_k=3)
    return QueryFusionRetriever([vector, bm25], similarity_top_k=3, num_queries=1, mode="reciprocal_rerank", use_async=False)


def extractive_answer(question: str, nodes) -> str:
    sents = [(s.strip(), n.metadata["kb"]) for n in nodes for s in re.split(r"(?<=[.!?])\s+", n.get_content()) if len(s.split()) > 3]
    sims = embed([s for s, _ in sents]) @ embed([question])[0]
    best = [sents[i] for i in np.argsort(-sims)[:2]]
    return " ".join(f"{s} [{kb}]" for s, kb in best)


def answer(question: str, retriever=None) -> dict:
    retriever = retriever or build()
    nodes = retriever.retrieve(question)
    context = "\n".join(f"[{n.metadata['kb']}] {n.get_content()}" for n in nodes)
    if os.getenv("OPENAI_API_KEY"):
        from openai import OpenAI
        text = OpenAI().responses.create(model="gpt-6.2-sol", input=PROMPT.format(context=context, question=question), reasoning={"effort": "low"}).output_text
        mode = "llm (gpt-6.2-sol)"
    else:
        text, mode = extractive_answer(question, nodes), "extractive (offline)"
    return {"question": question, "sources": [(n.metadata["kb"], round(float(n.score or 0), 4)) for n in nodes], "answer": text, "mode": mode,
            "prompt_tokens_estimate": len(PROMPT.format(context=context, question=question)) // 4}


if __name__ == "__main__":
    r = build()
    for q in sys.argv[1:] or ["my vpn keeps disconnecting all the time", "what does error 0x80070005 mean?"]:
        out = answer(q, r)
        print(f"Q: {out['question']}\n   sources {out['sources']}\n   {out['mode']}: {out['answer']}")
