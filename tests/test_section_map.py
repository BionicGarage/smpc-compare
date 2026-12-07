"""Tests for the SmPC -> FI section mapping."""

from pathlib import Path

import pytest

from smpc_compare.section_map import SECTION_MAP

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
