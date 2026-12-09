"""Find out which version of each document was compared."""

import re

from pypdf import PdfReader


def find_fi_status(fi_text: str) -> str:
    """Return the date of the FI, for example "Mai 2026", or "" if there is none."""
    # The heading can also appear earlier in the text, so take the last match.
    matches = re.findall(r"^Stand der Information:?\s+(.+?)\.?$", fi_text, re.MULTILINE)
    return matches[-1] if matches else ""


def find_fi_version(fi_text: str) -> str:
    """Return the version number of the FI, for example "LLD V012", or "" if there is none."""
    match = re.search(r"LLD\s*V\s*\d+", fi_text)
    return match.group() if match else ""


def find_pdf_date(pdf_path) -> str:
    """Return the date when the PDF was last changed, for example "2025-11-10", or ""."""
    metadata = PdfReader(pdf_path).metadata
    if metadata is None or metadata.modification_date is None:
        return ""
    return metadata.modification_date.strftime("%Y-%m-%d")
