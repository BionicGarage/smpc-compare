"""Tests for stage 1: text extraction from PDFs."""

from pathlib import Path

import pytest

from smpc_compare.extract import (
    extract_text,
    keep_annex_i,
    remove_fi_footer,
    remove_page_numbers,
    save_text,
)

RAW = Path("data/raw")
SMPC_PDF = RAW / "alecensa-epar-product-information_en.pdf"
FI_PDF = RAW / "alecensa-swissmedic-professional-information_de.pdf"

# The PDFs are not on GitHub, so skip the tests if they are missing.
needs_pdfs = pytest.mark.skipif(
    not (SMPC_PDF.exists() and FI_PDF.exists()),
    reason="source PDFs not downloaded to data/raw/",
)


@needs_pdfs
def test_smpc_text_contains_section_headings():
    text = extract_text(SMPC_PDF)
    assert isinstance(text, str)
    assert "4.1" in text
    assert "Therapeutic indications" in text


@needs_pdfs
def test_fi_text_contains_german_headings():
    text = extract_text(FI_PDF)
    assert "Kontraindikationen" in text
    assert "Dosierung" in text


def test_keep_annex_i_cuts_at_annex_ii():
    text = "ANNEX I\n4.1 Indications\nANNEX II\nManufacturer"
    result = keep_annex_i(text)
    assert "4.1 Indications" in result
    assert "ANNEX II" not in result
    assert "Manufacturer" not in result


def test_keep_annex_i_without_annex_ii_returns_text():
    text = "4.1 Indications\n4.2 Posology"
    assert keep_annex_i(text) == text


def test_save_text_writes_file(tmp_path):
    # tmp_path is a fresh temporary folder that pytest creates for each test.
    out_file = tmp_path / "interim" / "example.txt"
    save_text("Überdosierung\n4.9 Overdose", out_file)
    assert out_file.exists()
    assert out_file.read_text(encoding="utf-8") == "Überdosierung\n4.9 Overdose"


def test_remove_page_numbers_drops_number_lines():
    text = "4.8 Undesirable effects\n12\nNausea was common.\n 13 \n4.9 Overdose"
    expected = "4.8 Undesirable effects\nNausea was common.\n4.9 Overdose"
    assert remove_page_numbers(text) == expected


def test_remove_page_numbers_keeps_numbers_inside_text():
    text = "Take 600 mg twice daily.\n4.2 Posology"
    assert remove_page_numbers(text) == text


def test_remove_fi_footer_drops_footer_with_any_date():
    text = "Kontraindikationen\nStand der Information: 05.2026\nÜberempfindlichkeit\nStand der Information: 11.2024"
    assert remove_fi_footer(text) == "Kontraindikationen\nÜberempfindlichkeit"


def test_remove_fi_footer_keeps_section_heading():
    text = "Stand der Information\nMai 2026."
    assert remove_fi_footer(text) == text


def test_fi_page_number_is_removed():
    text = "Stand der Information\n15/16\nMärz 2026\nStand der Information: 03.2026\n16/16"
    assert remove_fi_footer(text) == "Stand der Information\nMärz 2026"
