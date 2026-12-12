"""Tests for stage 4 with small hand-made examples."""

from smpc_compare.evaluate import countable, precision, recall, relevance_agreement


def finding(correct, duplicate_of=None):
    return {"correct": correct, "duplicate_of": duplicate_of}


def test_countable_skips_duplicates_and_unrated_findings():
    findings = [finding(True), finding(None), finding(True, duplicate_of="4.4-01")]
    assert countable(findings) == [finding(True)]


def test_precision_is_share_of_correct_findings():
    findings = [finding(True), finding(True), finding(True), finding(False)]
    assert precision(findings) == 0.75


def test_recall_counts_missed_differences():
    findings = [finding(True), finding(True), finding(True), finding(False)]
    assert recall(findings, ["a difference Claude did not find"]) == 0.75


def test_recall_is_perfect_if_nothing_was_missed():
    assert recall([finding(True), finding(False)], []) == 1.0


def rated(correct, model, gold):
    return {"correct": correct, "model_relevance": model, "gold_relevance": gold}


def test_relevance_agreement_ignores_wrong_findings():
    findings = [rated(True, "high", "high"), rated(True, "medium", "high"), rated(False, "low", None)]
    assert relevance_agreement(findings) == 0.5
