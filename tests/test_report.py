"""Tests for the HTML report: no API key, no network, no cost."""

from smpc_compare.report import count_relevance, find_places, render_card, render_low_list, render_section

LABELS = {"quotes": "Quotes", "found_in": "Found in", "no_quote": "Not mentioned"}
GROUP = {
    "topic": "Dose",
    "summary": "The FI says <2 tablets.",
    "relevance": "high",
    "findings": [{"section": "4.2", "rubric": "Dosierung/Anwendung", "fi_quote": "Zwei Tabletten", "smpc_quote": ""}],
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


def test_places_are_listed_once():
    findings = [{"rubric": "Dosierung"}, {"rubric": "Warnhinweise"}, {"rubric": "Dosierung"}]
    assert find_places(findings) == "Dosierung · Warnhinweise"


LOW = {**GROUP, "relevance": "low", "topic": "Storage", "summary": "Below <30 °C."}


def test_low_list_is_plain_and_escaped():
    assert render_low_list([LOW]) == "<ul><li>Storage: Below &lt;30 °C.</li></ul>"


def test_section_shows_high_before_low():
    html = render_section("Dosierung/Anwendung", [LOW, GROUP], LABELS)
    assert html.index("Dose") < html.index("Storage")
