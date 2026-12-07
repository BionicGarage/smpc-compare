"""Tests for stage 3 with a fake client: no API key, no network, no cost."""

import json
from types import SimpleNamespace

from smpc_compare.compare import build_user_message, compare_section
from smpc_compare.pilot import quote_found, quote_status

FAKE_ANSWER = {
    "ema_section": "4.3",
    "fi_rubric": "Kontraindikationen",
    "summary_de": "Keine relevanten Unterschiede.",
    "differences": [],
}


class FakeMessages:
    def __init__(self):
        self.last_request = None

    def create(self, **request):
        self.last_request = request
        return SimpleNamespace(
            stop_reason="end_turn",
            content=[SimpleNamespace(type="text", text=json.dumps(FAKE_ANSWER))],
            usage=SimpleNamespace(input_tokens=100, output_tokens=20),
        )


class FakeClient:
    def __init__(self):
        self.beta = SimpleNamespace(messages=FakeMessages())


def test_compare_section_returns_parsed_json_and_usage():
    client = FakeClient()
    result = compare_section(client, "SmPC text", "FI text", "4.3", "Kontraindikationen")
    assert result["differences"] == []
    assert result["usage"] == {"input_tokens": 100, "output_tokens": 20}
    request = client.beta.messages.last_request
    assert request["output_config"]["format"]["type"] == "json_schema"


def test_user_message_contains_focus_and_both_documents():
    message = build_user_message("SMPC", "FI", "4.3", "Kontraindikationen")
    assert "4.3" in message and "«Kontraindikationen»" in message
    assert "<smpc>\nSMPC\n</smpc>" in message and "<fi>\nFI\n</fi>" in message


def test_quote_found_ignores_double_spaces():
    text = "Alecensa  ist  kontraindiziert\nbei Patienten"
    assert quote_found("Alecensa ist kontraindiziert bei Patienten", text)
    assert not quote_found("erfundenes Zitat", text)


def test_empty_quote_is_never_found():
    text = "Alecensa ist kontraindiziert"
    assert not quote_found("", text)
    assert not quote_found("   ", text)


def test_quote_status_labels():
    text = "Alecensa ist kontraindiziert"
    assert quote_status("", text) == "no quote"
    assert quote_status("ist kontraindiziert", text) == "found"
    assert quote_status("erfunden", text) == "NOT FOUND"
