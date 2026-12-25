import features
import ner
import preprocess
from hf_tokens import subwords


def test_normalise_removes_noise():
    assert preprocess.normalise("The VPNs were dropping 3 times!") == "vpn drop time"


def test_custom_entities():
    ents = ner.build()("Maddy from PaddyMaddy logged INC0010002 about PM-INV-1042 in PM Desk.").ents
    labels = {(e.text, e.label_) for e in ents}
    assert {("INC0010002", "TICKET_ID"), ("PM-INV-1042", "INVOICE_ID"), ("PM Desk", "PRODUCT"), ("PaddyMaddy", "ORG")} <= labels


def test_ner_runs_on_all_texts():
    out = ner.main()
    assert len(out) == 4 and any(lbl == "MONEY" for row in out for _, lbl in row)


def test_features_and_lemmas_measured():
    r = features.main()
    assert r["raw"] > 0.9 and r["lemmatised"] > 0.9 and r["vocab"] > 100


def test_wordpiece_splits_unknown_words():
    toks = subwords(["PaddyMaddy"])[0]
    assert len(toks) > 1 and any(t.startswith("##") for t in toks)
