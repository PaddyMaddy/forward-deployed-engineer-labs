"""Named entities with spaCy, plus our own entity types (ticket and invoice numbers, products) with an EntityRuler.
Writes outputs/entities.html (displaCy) to show the client."""
from __future__ import annotations

from pathlib import Path

import spacy
from spacy import displacy

HERE = Path(__file__).parent
PATTERNS = [
    {"label": "TICKET_ID", "pattern": [{"TEXT": {"REGEX": r"^INC\d{7}$"}}]},
    # spaCy splits "PM-INV-1042" into "PM", "-", "INV-1042": match the token sequence, not one token
    {"label": "INVOICE_ID", "pattern": [{"TEXT": "PM"}, {"TEXT": "-"}, {"TEXT": {"REGEX": r"^INV-\d{3,}$"}}]},
    {"label": "PERSON", "pattern": [{"TEXT": {"IN": ["Paddy", "Maddy"]}}]},          # staff names the small model confuses
    {"label": "GPE", "pattern": [{"TEXT": {"IN": ["Austin", "Denver", "Seattle", "Chicago"]}}]},   # our office cities
    {"label": "PRODUCT", "pattern": "PM Desk"},
    {"label": "PRODUCT", "pattern": [{"LOWER": "microsoft"}, {"LOWER": {"IN": ["teams", "authenticator"]}}]},
    {"label": "PRODUCT", "pattern": "ServiceNow"},
    {"label": "ORG", "pattern": "PaddyMaddy"},
]


def build():
    nlp = spacy.load("en_core_web_sm")
    ruler = nlp.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": True})
    ruler.add_patterns(PATTERNS)
    return nlp


def main() -> list[list[tuple[str, str]]]:
    texts = [t for t in (HERE / "data" / "texts.txt").read_text(encoding="utf-8").splitlines() if t.strip()]
    plain, custom = spacy.load("en_core_web_sm"), build()
    out = []
    for t in texts:
        a = [(e.text, e.label_) for e in plain(t).ents]
        b = [(e.text, e.label_) for e in custom(t).ents]
        out.append(b)
        print(f"text: {t[:70]}...")
        print(f"  spaCy model only : {a}")
        print(f"  + EntityRuler    : {b}")
    (HERE / "outputs").mkdir(exist_ok=True)
    html = displacy.render([custom(t) for t in texts], style="ent", page=True)
    (HERE / "outputs" / "entities.html").write_text(html, encoding="utf-8")
    print("saved outputs/entities.html")
    return out


if __name__ == "__main__":
    main()
