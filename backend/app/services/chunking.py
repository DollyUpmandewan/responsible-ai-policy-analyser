from dataclasses import dataclass

from app.services.pdf import ExtractedPage


@dataclass(frozen=True)
class TextChunk:
    page_number: int
    section_hint: str | None
    content: str


def chunk_pages(pages: list[ExtractedPage], max_chars: int = 1800, overlap: int = 200) -> list[TextChunk]:
    chunks: list[TextChunk] = []
    for page in pages:
        text = " ".join(page.text.split())
        if not text:
            continue
        section_hint = _section_hint(page.text)
        start = 0
        while start < len(text):
            end = min(start + max_chars, len(text))
            content = text[start:end].strip()
            if content:
                chunks.append(TextChunk(page.page_number, section_hint, content))
            if end == len(text):
                break
            start = max(0, end - overlap)
    return chunks


def _section_hint(text: str) -> str | None:
    for line in text.splitlines():
        candidate = line.strip()
        if 4 <= len(candidate) <= 120:
            return candidate
    return None

