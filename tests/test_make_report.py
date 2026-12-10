"""Tests for loading the results: no API key, no network, no cost."""

import json

from smpc_compare import make_report


def test_the_newest_result_is_used(tmp_path, monkeypatch):
    monkeypatch.setattr(make_report, "SECTIONS", ["4.1"])
    for stamp, topic in [("2026-12-09_2324", "new"), ("2026-12-07_1920", "old")]:
        path = tmp_path / f"alecensa_4.1_Indikationen_{stamp}.json"
        path.write_text(json.dumps({"differences": [{"topic": topic}]}), encoding="utf-8")

    findings = make_report.load_findings(tmp_path, "alecensa", {"4.1": ["Indikationen"]})

    assert findings == [
        {"topic": "new", "id": "4.1-01", "section": "4.1", "rubric": "Indikationen"}
    ]
