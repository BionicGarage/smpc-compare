"""Tests for stage 3 with a fake client: no API key, no network, no cost."""

import json
from types import SimpleNamespace

from smpc_compare.compare import build_user_content, compare_section
from smpc_compare.pilot import estimate_cost, quote_found, quote_status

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
            usage=SimpleNamespace(
                input_tokens=100,
                cache_creation_input_tokens=50,
                cache_read_input_tokens=None,
                output_tokens=20,
            ),
        )


class FakeClient:
    def __init__(self):
        self.beta = SimpleNamespace(messages=FakeMessages())


def test_compare_section_returns_parsed_json_and_usage():
    client = FakeClient()
    result = compare_section(client, "SmPC text", "FI text", "4.3", "Kontraindikationen")
    assert result["differences"] == []
    assert result["usage"] == {
        "input_tokens": 100,
        "cache_write_tokens": 50,
        "cache_read_tokens": 0,
        "output_tokens": 20,
    }
    request = client.beta.messages.last_request
    assert request["output_config"]["format"]["type"] == "json_schema"


def test_documents_come_first_and_are_cached():
    documents, focus = build_user_content("SMPC", "FI", "4.3", "Kontraindikationen")
    assert "<smpc>\nSMPC\n</smpc>" in documents["text"]
    assert "<fi>\nFI\n</fi>" in documents["text"]
    assert documents["cache_control"] == {"type": "ephemeral"}
    assert "4.3" in focus["text"] and "«Kontraindikationen»" in focus["text"]
    assert "cache_control" not in focus


def test_documents_block_is_identical_for_every_section():
    first = build_user_content("SMPC", "FI", "4.1", "Indikationen")
    second = build_user_content("SMPC", "FI", "4.4", "Warnhinweise")
    assert first[0] == second[0]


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


def test_estimate_cost_uses_cheaper_cache_reads():
    usage = {"input_tokens": 0, "cache_write_tokens": 0, "cache_read_tokens": 1_000_000, "output_tokens": 0}
    assert estimate_cost(usage) == 0.20
