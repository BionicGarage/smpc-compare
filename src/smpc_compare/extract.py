"""Stage 1: extract plain text from a PDF file."""

import re
from pathlib import Path

from pypdf import PdfReader


def extract_text(pdf_path: Path) -> str:
    """Return the text of all pages of the PDF at pdf_path as one string.

    Pages are separated by a newline.
    """
    reader = PdfReader(pdf_path)
    pages_text = []
    for page in reader.pages:
        page_text = page.extract_text()
        pages_text.append(page_text)
    return "\n".join(pages_text)


def keep_annex_i(text: str) -> str:
    """Return only Annex I (the SmPC) of an EMA product information text.

    Everything from the heading "ANNEX II" onwards is cut off.
    If "ANNEX II" is not found, the text is returned unchanged.
    """
    position = text.find("ANNEX II")
    if position == -1:
        return text
    return text[:position]


def save_text(text: str, out_path: Path) -> None:
    """Write text to the file out_path (UTF-8), creating folders if needed."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as file:
        file.write(text)


def remove_page_numbers(text: str) -> str:
    """Remove lines that contain nothing but a number (page numbers)."""
    kept_lines = []
    for line in text.splitlines():
        if not line.strip().isdigit():
            kept_lines.append(line)
    return "\n".join(kept_lines)


def remove_fi_footer(text: str) -> str:
    """Remove the page footer of a Swiss FI.

    The footer is "Stand der Information: MM.YYYY" and a page number like "15/16".

    The real section heading "Stand der Information" (without colon) is kept.
    """
    kept_lines = []
    for line in text.splitlines():
        is_date = line.strip().startswith("Stand der Information:")
        is_page_number = re.fullmatch(r"\d+/\d+", line.strip())
        if not is_date and not is_page_number:
            kept_lines.append(line)
    return "\n".join(kept_lines)
