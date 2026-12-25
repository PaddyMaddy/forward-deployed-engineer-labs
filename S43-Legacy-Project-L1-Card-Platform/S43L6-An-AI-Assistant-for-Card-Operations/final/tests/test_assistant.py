from assistant.evals import run
from assistant.graph import ask


def test_all_evals_pass():
    passed, total, fails = run()
    assert passed == total, fails


def test_assistant_never_writes():
    r = ask("Please waive the interest for account 103")
    assert r["intent"] == "write_request" and "ticket" in r["answer"]
