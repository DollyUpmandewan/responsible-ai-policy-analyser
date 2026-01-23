from dataclasses import dataclass
from pathlib import Path

import fitz


@dataclass(frozen=True)
class ExtractedPage:
    page_number: int
    text: str


@dataclass(frozen=True)
class PdfExtraction:
    pages: list[ExtractedPage]
    page_count: int
    requires_ocr: bool


def extract_pdf_text(path: Path, min_chars_per_page: int = 40) -> PdfExtraction:
    doc = fitz.open(path)
    pages: list[ExtractedPage] = []
    for index, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        pages.append(ExtractedPage(page_number=index, text=text))

    text_pages = [page for page in pages if len(page.text) >= min_chars_per_page]
    requires_ocr = bool(pages) and len(text_pages) / len(pages) < 0.5
    return PdfExtraction(pages=pages, page_count=len(pages), requires_ocr=requires_ocr)

