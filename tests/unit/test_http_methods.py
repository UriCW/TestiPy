import json
from unittest.mock import patch

import pytest
import requests

from testirequesti import patch_requests


URL = "https://example.org/items"
METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS")


@pytest.fixture
def capture(tmp_path):
    entries = [
        {
            "request": {"method": method, "url": URL},
            "response": {
                "status": 200,
                "headers": [],
                "cookies": [],
                "content": {} if method == "HEAD" else {"text": method},
            },
        }
        for method in METHODS
    ]
    path = tmp_path / "example.har"
    path.write_text(json.dumps({"log": {"entries": entries}}))
    return str(path)


@pytest.mark.parametrize("method", METHODS)
def test_same_url_different_methods(capture, method):
    @patch_requests(capture)
    def replay(url):
        return getattr(requests, method.lower())(url)

    with patch.object(requests.Session, "send", side_effect=AssertionError):
        response = replay(URL)
    assert response.text == ("" if method == "HEAD" else method)
    assert response.status_code == 200


def test_request_and_positional_body(capture):
    @patch_requests(capture)
    def replay():
        assert requests.request("patch", URL).text == "PATCH"
        assert requests.post(URL, {"name": "item"}).text == "POST"

    with patch.object(requests.Session, "send", side_effect=AssertionError):
        replay()


def test_restore_after_unmatched_request(capture):
    original = requests.request
    original_api = requests.api.request

    @patch_requests(capture)
    def replay():
        requests.request("TRACE", URL)

    with patch.object(requests.Session, "send", side_effect=AssertionError):
        with pytest.raises(Warning, match="No packets matched"):
            replay()

    assert requests.request is original
    assert requests.api.request is original_api
