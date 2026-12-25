"""Read PDF page text with pypdf."""

from pathlib import Path
from pypdf import PdfReader


def read_pdf(path: Path) -> list[str]:
    """Return one extracted text string per page; empty pages return an empty string."""
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text is None:
            page_text = ""
        pages.append(page_text)
    return pages


def has_text(pages: list[str]) -> bool:
    """Return whether at least one page contains extractable text."""
    for page_text in pages:
        if page_text.strip() != "":
            return True
    return False
