"""Tests for finding the document versions."""

from pypdf import PdfWriter

from smpc_compare.versions import find_fi_status, find_fi_version, find_pdf_date


def test_fi_status_is_the_line_after_the_heading():
    assert find_fi_status("Basel.\nStand der Information\nMai 2026.\n") == "Mai 2026"


def test_missing_fi_status_is_empty():
    assert find_fi_status("Zulassungsinhaberin\nBasel.") == ""


def test_fi_version_is_the_lld_number():
    assert find_fi_version("Mai 2026.\nLLD V012\n") == "LLD V012"


def test_missing_fi_version_is_empty():
    assert find_fi_version("Mai 2026.") == ""


def save_pdf(path, metadata):
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    writer.add_metadata(metadata)
    writer.write(path)


def test_pdf_date_comes_from_the_metadata(tmp_path):
    save_pdf(tmp_path / "a.pdf", {"/ModDate": "D:20251110134035+01'00'"})
    assert find_pdf_date(tmp_path / "a.pdf") == "2025-11-10"


def test_missing_pdf_date_is_empty(tmp_path):
    save_pdf(tmp_path / "a.pdf", {})
    assert find_pdf_date(tmp_path / "a.pdf") == ""
