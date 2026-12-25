"""How a transformer sees the same text: subword (WordPiece) tokens instead of words, and why that matters for names
and codes. Optional: a Hugging Face NER model for comparison with spaCy (downloads about 430 MB)."""
import sys

from transformers import AutoTokenizer

TOKENIZER = "sentence-transformers/all-MiniLM-L6-v2"     # a BERT WordPiece tokenizer, about 1 MB
NER_MODEL = "dslim/bert-base-NER"                          # optional, larger download


def subwords(texts: list[str]) -> list[list[str]]:
    tok = AutoTokenizer.from_pretrained(TOKENIZER)
    return [tok.tokenize(t) for t in texts]


def hf_ner(text: str):
    from transformers import pipeline
    ner = pipeline("token-classification", model=NER_MODEL, aggregation_strategy="simple")
    return [(e["word"], e["entity_group"], round(float(e["score"]), 3)) for e in ner(text)]


if __name__ == "__main__":
    for t, toks in zip(["PaddyMaddy", "unbelievably", "INC0010002", "Austin office VPN"], subwords(["PaddyMaddy", "unbelievably", "INC0010002", "Austin office VPN"])):
        print(f"{t!r:<24} -> {toks}")
    if "--ner" in sys.argv:
        print(hf_ner("Maddy from PaddyMaddy reported a VPN outage in the Austin office."))
