"""Tests for backer update drafting with a mocked LLM endpoint."""

import json

from unittest.mock import patch

import campaign_planner.backer_updates as bu
from campaign_planner.backer_updates import draft_update


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_draft_update_success(monkeypatch):
    def fake_urlopen(req):
        payload = {"choices": [{"message": {"content": "We are on track. Thank you for backing."}}]}
        return FakeResponse(payload)

    monkeypatch.setattr(bu, "urlopen", fake_urlopen)
    result = draft_update("http://localhost:11434/v1", "llama3", "Campaign launched, 20% funded")
    assert "We are on track" in result


def test_draft_update_error_message():
    with patch.object(bu, "urlopen", side_effect=bu.URLError("connection refused")):
        result = draft_update("http://localhost:11434/v1", "llama3", "context")
    assert "Error contacting LLM endpoint" in result
