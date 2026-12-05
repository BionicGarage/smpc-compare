"""Tests for stage 1: text extraction from PDFs."""

from pathlib import Path

import pytest

from smpc_compare.extract import extract_text, keep_annex_i, save_text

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
