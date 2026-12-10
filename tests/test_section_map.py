"""Tests for the SmPC -> FI section mapping."""

from pathlib import Path

import pytest

from smpc_compare.section_map import SECTION_MAP, load_section_map

FI_TEXT = Path("data/interim/alecensa_fi_de.txt")


def test_map_has_sections_4_1_to_4_9():
    expected = [f"4.{n}" for n in range(1, 10)]
    assert list(SECTION_MAP.keys()) == expected


def test_every_section_has_a_heading():
    for section, heading in SECTION_MAP.items():
        assert heading != "", f"Section {section} has no FI heading yet"


@pytest.mark.skipif(not FI_TEXT.exists(), reason="run the CLI first")
def test_every_heading_is_a_full_line_in_the_fi():
    fi_lines = FI_TEXT.read_text(encoding="utf-8").splitlines()
    for section, heading in SECTION_MAP.items():
        assert heading in fi_lines, f"'{heading}' ({section}) not found as a line"


MAP_JSON = Path("data/section_map.json")


def test_load_section_map_returns_rubric_lists():
    section_map = load_section_map(MAP_JSON)
    assert section_map["4.3"] == ["Kontraindikationen"]
    assert section_map["6.2"] == ["Sonstige Hinweise"]
    assert section_map["9"] == []  # no Swiss equivalent
    assert len(section_map) == 25


def test_load_section_map_agrees_with_handwritten_dict():
    section_map = load_section_map(MAP_JSON)
    for section, heading in SECTION_MAP.items():
        assert section_map[section] == [heading]
