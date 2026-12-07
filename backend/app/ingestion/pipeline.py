from pathlib import Path

import pymupdf

from app.ingestion.models import (
    DocumentExtraction,
    ExtractionMethod,
    PageExtraction,
)
from app.ingestion.normalizer import normalize_nepali_text
from app.ingestion.ocr import TesseractOcr
from app.ingestion.pdf_extractor import PdfInspector, sha256_file


class PdfExtractionPipeline:
    def __init__(
        self,
        minimum_text_characters: int = 40,
        ocr: TesseractOcr | None = None,
    ) -> None:
        self.inspector = PdfInspector(minimum_text_characters)
        self.ocr = ocr

    def extract(self, source_path: Path) -> DocumentExtraction:
        source_path = source_path.resolve()
        pages: list[PageExtraction] = []

        with pymupdf.open(source_path) as document:
            for page_number in range(document.page_count):
                page = document.load_page(page_number)
                inspection = self.inspector.inspect_page(document, page_number)
                original = page.get_text("text")
                method = ExtractionMethod.DIRECT
                engine = None
                parameters: dict[str, object] = {}
                warning = None

                if inspection.needs_ocr:
                    method = ExtractionMethod.OCR
                    if self.ocr is None:
                        warning = "OCR required, but no OCR engine was configured."
                        original = ""
                        engine = "none"
                    else:
                        original, warning = self.ocr.extract_page(page)
                        engine = "tesseract"
                        parameters = {
                            "dpi": self.ocr.dpi,
                            "languages": self.ocr.languages,
                        }

                pages.append(
                    PageExtraction(
                        page_number=inspection.page_number,
                        text_original=original,
                        text_normalized=normalize_nepali_text(original),
                        method=method,
                        character_count=len(original),
                        engine=engine,
                        parameters=parameters,
                        warning=warning,
                    )
                )

        return DocumentExtraction(
            source_path=source_path,
            sha256=sha256_file(source_path),
            page_count=len(pages),
            pages=pages,
        )