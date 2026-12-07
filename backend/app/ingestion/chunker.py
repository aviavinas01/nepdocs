import re
import uuid
from dataclasses import dataclass

from app.ingestion.normalizer import normalize_nepali_text

CHAPTER_RE = re.compile(
    r"^\s*(chapter|chap\.?|अध्याय)\s*[:.\- ]*\s*([0-9०-९]+|[ivxlc]+)?",
    re.I,
)
SECTION_RE = re.compile(
    r"^\s*(?:section|sec\.?|दफा|धारा)\s*[:.\- ]*\s*([0-9०-९]+(?:\.[0-9०-९]+)?)",
    re.I,
)
SUBSECTION_RE = re.compile(
    r"^\s*([0-9०-९]+)\s*\(([0-9०-९]+|[कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहA-Za-z])\)",
)
CLAUSE_RE = re.compile(r"\(([0-9०-९]+|[कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहA-Za-z])\)")


@dataclass(frozen=True)
class LegalChunk:
    chunk_id: str
    document_id: str
    document_version: str
    text_original: str
    text_normalized: str
    chapter: str | None
    section: str | None
    subsection: str | None
    clause: str | None
    page_start: int
    page_end: int
    language: str | None
    fiscal_year: str | None
    effective_from: str | None
    effective_until: str | None
    document_status: str | None
    source_url: str | None


class LegalDocumentChunker:
    def __init__(self, target_characters: int = 2800, overlap_characters: int = 300) -> None:
        self.target_characters = target_characters
        self.overlap_characters = overlap_characters

    def _detect_heading(self, line: str) -> tuple[str | None, str | None, str | None, str | None]:
        chapter_match = CHAPTER_RE.match(line)
        section_match = SECTION_RE.match(line)
        subsection_match = SUBSECTION_RE.match(line)
        clause_matches = CLAUSE_RE.findall(line)

        chapter = chapter_match.group(2) if chapter_match else None
        section = section_match.group(1) if section_match else None
        subsection = subsection_match.group(2) if subsection_match else None
        clause = clause_matches[-1] if clause_matches else None
        return chapter, section, subsection, clause

    def split_text(
        self,
        text: str,
        page_start: int,
        page_end: int,
    ) -> list[tuple[str, int, int]]:
        if len(text) <= self.target_characters:
            return [(text, page_start, page_end)]

        pieces: list[tuple[str, int, int]] = []
        start = 0
        while start < len(text):
            end = min(start + self.target_characters, len(text))
            if end < len(text):
                split_at = text.rfind("\n\n", start, end)
                if split_at > start:
                    end = split_at
            piece = text[start:end].strip()
            if piece:
                pieces.append((piece, page_start, page_end))
            if end >= len(text):
                break
            start = max(start + 1, end - self.overlap_characters)
        return pieces

    def chunk_pages(
        self,
        document_id: str,
        document_version: str,
        pages: list,
        *,
        language: str | None = None,
        fiscal_year: str | None = None,
        effective_from: str | None = None,
        effective_until: str | None = None,
        document_status: str | None = None,
        source_url: str | None = None,
    ) -> list[LegalChunk]:
        chunks: list[LegalChunk] = []
        chapter: str | None = None
        section: str | None = None
        subsection: str | None = None
        clause: str | None = None
        buffer: list[str] = []
        buffer_start = 1
        buffer_end = 1

        def flush(end_page: int) -> None:
            nonlocal buffer, buffer_start, buffer_end
            text = "\n".join(buffer).strip()
            if not text:
                buffer = []
                return
            for piece, page_start, page_end in self.split_text(text, buffer_start, end_page):
                chunks.append(
                    LegalChunk(
                        chunk_id=str(uuid.uuid4()),
                        document_id=document_id,
                        document_version=document_version,
                        text_original=piece,
                        text_normalized=normalize_nepali_text(piece),
                        chapter=chapter,
                        section=section,
                        subsection=subsection,
                        clause=clause,
                        page_start=page_start,
                        page_end=page_end,
                        language=language,
                        fiscal_year=fiscal_year,
                        effective_from=effective_from,
                        effective_until=effective_until,
                        document_status=document_status,
                        source_url=source_url,
                    )
                )
            buffer = []

        for page in pages:
            page_number = getattr(page, "page_number", buffer_end)
            text = getattr(page, "text_original", "") or ""
            if not buffer:
                buffer_start = page_number
            buffer_end = page_number

            for line in text.splitlines():
                heading_chapter, heading_section, heading_subsection, heading_clause = (
                    self._detect_heading(line)
                )
                heading_detected = any(
                    value is not None
                    for value in (
                        heading_chapter,
                        heading_section,
                        heading_subsection,
                        heading_clause,
                    )
                )
                if heading_detected and buffer:
                    flush(page_number)
                if heading_chapter is not None:
                    chapter = heading_chapter
                if heading_section is not None:
                    section = heading_section
                    subsection = None
                    clause = None
                if heading_subsection is not None:
                    subsection = heading_subsection
                    clause = None
                if heading_clause is not None:
                    clause = heading_clause
                buffer.append(line)

        if buffer:
            flush(buffer_end)
        return chunks