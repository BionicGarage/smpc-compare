"""Tests for the public website."""

from smpc_compare.make_site import clean_comment, disagreements


def rated(correct, model, gold):
    return {"correct": correct, "model_relevance": model, "gold_relevance": gold}


def test_disagreements_keeps_wrong_and_differently_rated_findings():
    same = rated(True, "high", "high")
    other_level = rated(True, "medium", "high")
    wrong = rated(False, "low", None)
    assert disagreements([same, other_level, wrong]) == [other_level, wrong]


def test_clean_comment_removes_date_and_name():
    assert clean_comment("2026-12-12, Nikolaus: listed in one label.") == "listed in one label."
    assert clean_comment("Rated by Nikolaus: no content change.") == "no content change."
