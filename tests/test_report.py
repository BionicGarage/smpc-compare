"""Tests for the HTML report: no API key, no network, no cost."""

from smpc_compare.report import count_relevance, render_card

LABELS = {"quotes": "Quotes", "no_quote": "Not mentioned"}
GROUP = {
    "topic": "Dose",
    "summary": "The FI says <2 tablets.",
    "relevance": "high",
    "findings": [{"section": "4.2", "fi_quote": "Zwei Tabletten", "smpc_quote": ""}],
}


def test_count_relevance():
    groups = [{"relevance": "high"}, {"relevance": "low"}, {"relevance": "high"}]
    assert count_relevance(groups) == {"high": 2, "medium": 0, "low": 1}


def test_card_shows_the_fi_before_the_smpc():
    html = render_card(GROUP, LABELS)
    assert html.index("FI (4.2)") < html.index("SmPC (4.2)")
    assert "Not mentioned" in html


def test_special_characters_are_escaped():
    assert "&lt;2 tablets" in render_card(GROUP, LABELS)
