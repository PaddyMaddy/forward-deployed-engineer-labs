import base64
import json

from PIL import Image

import baseline_classifier
import vision_requests as vr
from classify_docs import LABELS
from image_qa import local_answer


def test_baseline_classifies_every_sample():
    for name, label in LABELS.items():
        assert baseline_classifier.classify(f"data/images/{name}").doc_type == label


def test_blurred_scan_goes_to_human_review():
    good = baseline_classifier.classify("data/images/invoice_pm-inv-2041.png")
    scan = baseline_classifier.classify("data/images/invoice_pm-inv-2041_scan.png")
    assert good.readable and not scan.readable and scan.confidence < good.confidence
    assert good.key_fields["invoice_number"] == "PM-INV-2041" and good.key_fields["total"] == "9,136.30"


def test_images_are_capped_and_requests_have_the_right_shape(tmp_path):
    big = tmp_path / "big.png"
    Image.new("RGB", (4000, 3000), "white").save(big)
    b64, mime, size = vr.prepare_image(big)
    assert max(size) == vr.MAX_SIDE and mime == "image/png" and base64.b64decode(b64)[:4] == b"\x89PNG"
    o = vr.build_openai(b64, mime, "p")
    assert o["input"][0]["content"][1]["image_url"].startswith("data:image/png;base64,") and o["text"]["format"]["strict"]
    a = vr.build_anthropic(b64, mime, "p")["messages"][0]["content"]
    assert a[0]["type"] == "image" and a[0]["source"]["type"] == "base64" and a[1]["type"] == "text"
    g = vr.build_gemini(b64, mime, "p")
    assert g["input"][1] == {"type": "image", "data": b64, "mime_type": "image/png"} and g["response_format"]["mime_type"] == "application/json"


def test_screenshot_answer_quotes_the_error_and_the_fix():
    ans = local_answer()
    assert "Error 809" in ans and "TLS fallback" in ans and "PaddyMaddy-UDP" in ans
