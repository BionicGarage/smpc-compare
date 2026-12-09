"""Tests for merging findings: no API key, no network, no cost."""

import pytest

from smpc_compare import merge
from smpc_compare.merge import build_groups, highest_relevance


def finding(finding_id, relevance="low"):
    return {"id": finding_id, "relevance": relevance}


FINDINGS = [finding("4.2-01"), finding("4.3-01"), finding("4.4-01")]


def test_highest_relevance_wins():
    assert highest_relevance([finding("a", "low"), finding("b", "high"), finding("c", "medium")]) == "high"
    assert highest_relevance([finding("a", "low"), finding("b", "medium")]) == "medium"
    assert highest_relevance([finding("a", "low")]) == "low"


def test_group_appears_at_its_first_finding():
    answer = [{"finding_ids": ["4.3-01"]}, {"finding_ids": ["4.4-01", "4.2-01"]}]
    groups = build_groups(FINDINGS, answer)
    ids = [[f["id"] for f in group["findings"]] for group in groups]
    assert ids == [["4.2-01", "4.4-01"], ["4.3-01"]]


def test_lost_finding_is_an_error():
    with pytest.raises(ValueError):
        build_groups(FINDINGS, [{"finding_ids": ["4.2-01", "4.3-01"]}])


def test_report_language_is_sent_to_claude(monkeypatch):
    sent = {}

    def fake_ask_claude(client, prompt_file, schema_file, content):
        sent["content"] = content
        return {"groups": [{"finding_ids": ["4.2-01"]}], "usage": {}}

    monkeypatch.setattr(merge, "ask_claude", fake_ask_claude)
    merge.merge_findings(None, [finding("4.2-01")], language="fr")
    assert sent["content"].startswith("Report language: French")
