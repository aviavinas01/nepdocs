import hashlib
from pathlib import Path

import pymupdf

from app.ingestion.models import PageInspection


class PdfInspector:
    def __init__(self, minimum_text_characters: int = 40) -> None:
        self.minimum_text_characters = minimum_text_characters

    def inspect_page(self, document: pymupdf.Document, page_number: int) -> PageInspection:
        page = document.load_page(page_number)
        text = page.get_text("text").strip()
        image_count = len(page.get_images(full=True))
        character_count = len(text)
        needs_ocr = character_count < self.minimum_text_characters
        return PageInspection(
            page_number=page_number + 1,
            character_count=character_count,
            image_count=image_count,
            needs_ocr=needs_ocr,
        )

    def inspect(self, source_path: Path) -> list[PageInspection]:
        with pymupdf.open(source_path) as document:
            return [
                self.inspect_page(document, page_number)
                for page_number in range(document.page_count)
            ]


def sha256_file(source_path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with source_path.open("rb") as source:
        for chunk in iter(lambda: source.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()