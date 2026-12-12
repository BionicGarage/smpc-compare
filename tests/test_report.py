"""Tests for the HTML report: no API key, no network, no cost."""

from smpc_compare.report import (
    count_relevance,
    find_places,
    render_card,
    render_header,
    render_low_list,
    render_page,
    render_section,
)

LABELS = {"quotes": "Quotes", "found_in": "Found in", "no_quote": "Not mentioned",
          "title": "Comparison", "key_points": "Key differences", "relevance": "Relevance", "footer": "Sources"}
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
    assert find_places(findings, LABELS) == "Dosierung · Warnhinweise"


LOW = {**GROUP, "relevance": "low", "topic": "Storage", "summary": "Below <30 °C."}


def test_low_list_is_plain_and_escaped():
    assert render_low_list([LOW]) == "<ul><li>Storage: Below &lt;30 °C.</li></ul>"


def test_section_shows_high_before_low():
    html = render_section("Dosierung/Anwendung", [LOW, GROUP], LABELS)
    assert html.index("Dose") < html.index("Storage")


def test_header_names_the_versions_and_the_key_differences():
    html = render_header("Alecensa", {"fi": "Mai 2026", "smpc": "2026-03-31"}, [GROUP, LOW], LABELS)
    assert "Mai 2026" in html
    assert "2026-03-31" in html
    assert "<li>Dose</li>" in html
    assert "Storage" not in html


def test_page_shows_each_rubric_once():
    html = render_page("<h1>Title</h1>", [GROUP, LOW], "", LABELS, "en")
    assert html.startswith("<!DOCTYPE html>")
    assert html.count("<h2>Dosierung/Anwendung</h2>") == 1


def test_levels_are_not_spelled_out():
    page = render_page(render_header("A", {"fi": "", "smpc": ""}, [GROUP, LOW], LABELS),
                       [GROUP, LOW], "", LABELS, "en")
    assert ">High<" not in page
    assert ">HIGH<" not in page
    assert ">Low<" not in page


def test_rubrics_are_translated_and_quotes_can_be_left_out():
    labels = {**LABELS, "rubrics": {"Dosierung/Anwendung": "Dosage/administration"}}
    html = render_section("Dosierung/Anwendung", [GROUP], labels, with_quotes=False)
    assert "<h2>Dosage/administration</h2>" in html
    assert "<details>" not in html
