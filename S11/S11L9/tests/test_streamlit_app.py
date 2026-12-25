"""Streamlit's own test harness runs the script headless and lets us click and type."""
import pytest

pytest.importorskip("streamlit", reason="install requirements.txt (streamlit) to run these tests")

from streamlit.testing.v1 import AppTest  # noqa: E402


def metrics(at):
    return {m.label: m.value for m in at.metric}


def test_defaults_show_open_tickets():
    at = AppTest.from_file("../streamlit_app.py").run()
    assert not at.exception
    assert metrics(at) == {"Tickets": "10", "Critical (P1)": "2", "Unassigned": "7", "Older than 24 h": "1"}


def test_filters_change_the_numbers():
    at = AppTest.from_file("../streamlit_app.py").run()
    at.sidebar.multiselect[0].set_value(["Network"]).run()
    assert metrics(at)["Tickets"] == "2"
    at.sidebar.toggle[0].set_value(False).run()
    at.sidebar.multiselect[0].set_value(["Hardware"]).run()
    assert metrics(at) == {"Tickets": "3", "Critical (P1)": "2", "Unassigned": "1", "Older than 24 h": "1"}
