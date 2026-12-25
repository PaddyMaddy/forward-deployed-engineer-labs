import pytest

from triage import classify, draft_reply, load_tickets


def test_classify_queue_priority_and_reasons():
    t = classify("My laptop battery is swelling and the case is bending")
    assert (t.queue, t.priority) == ("Hardware", 1) and "urgent words: swelling" in t.reasons
    assert classify("VPN keeps dropping every few minutes on home wifi").queue == "Network"
    assert classify("When is the next town hall?").queue == "Inquiry" and classify("When is the next town hall?").priority == 4


def test_reply_uses_the_queue_template():
    assert "VPN profile" in draft_reply("vpn drops", "Paddy") and draft_reply("vpn drops", "Paddy").startswith("Hi Paddy,")


def test_ages_are_computed_from_a_fixed_now():
    pytest.importorskip("pandas", reason="install requirements.txt (pandas)")
    df = load_tickets()
    assert len(df) == 12 and df.loc[df.number == "INC0010007", "age_hours"].item() == 66.5
