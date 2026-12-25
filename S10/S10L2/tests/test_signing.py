import base64

import pytest

from app.signing import SignatureError, sign, verify

NOW = 1_796_000_000
BODY = b'{"type":"incident.created","data":{"number":"INC0010101"}}'


def test_round_trip(secret):
    verify(secret, "msg_1", str(NOW), BODY, sign(secret, "msg_1", NOW, BODY), now=NOW)


def test_tampered_body_is_rejected(secret):
    with pytest.raises(SignatureError, match="no matching"):
        verify(secret, "msg_1", str(NOW), BODY.replace(b"0101", b"0999"), sign(secret, "msg_1", NOW, BODY), now=NOW)


def test_old_message_is_rejected_as_replay(secret):
    with pytest.raises(SignatureError, match="tolerance"):
        verify(secret, "msg_1", str(NOW - 301), BODY, sign(secret, "msg_1", NOW - 301, BODY), now=NOW)


def test_rotation_two_signatures_in_one_header(secret):
    old = "whsec_" + base64.b64encode(b"the-previous-practice-secret-value").decode()
    header = sign(old, "msg_1", NOW, BODY) + " " + sign(secret, "msg_1", NOW, BODY)
    verify(secret, "msg_1", str(NOW), BODY, header, now=NOW)


def test_missing_headers(secret):
    with pytest.raises(SignatureError, match="missing"):
        verify(secret, None, str(NOW), BODY, None, now=NOW)
