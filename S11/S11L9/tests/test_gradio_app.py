"""Launch the Gradio app on a local port and call it like any client would (gradio_client)."""
import pytest

pytest.importorskip("gradio", reason="install requirements.txt (gradio) to run these tests")

from gradio_client import Client  # noqa: E402

import gradio_app  # noqa: E402

PORT = 9351


@pytest.fixture(scope="module")
def url():
    gradio_app.demo.launch(server_name="127.0.0.1", server_port=PORT, prevent_thread_lock=True, quiet=True)
    yield f"http://127.0.0.1:{PORT}/"
    gradio_app.demo.close()


def test_triage_endpoint(url):
    queue, prio, reasons, reply = Client(url, verbose=False).predict("My laptop battery is swelling", api_name="/triage")
    assert (queue, prio) == ("Hardware", "P1 Critical") and "swelling" in reasons and reply.startswith("Hi there,")


def test_open_queue_endpoint(url):
    table = Client(url, verbose=False).predict(api_name="/open_queue")
    numbers = [row[0] for row in table["data"]]
    assert numbers[:2] == ["INC0010004", "INC0010006"] and "INC0010005" not in numbers and len(numbers) == 10
