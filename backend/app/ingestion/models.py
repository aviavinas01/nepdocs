from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path


class ExtractionMethod(StrEnum):
    DIRECT = "direct"
    OCR = "ocr"
    MIXED = "mixed"


@dataclass(frozen=True)
class PageInspection:
    page_number: int
    character_count: int
    image_count: int
    needs_ocr: bool


@dataclass(frozen=True)
class PageExtraction:
    page_number: int
    text_original: str
    text_normalized: str
    method: ExtractionMethod
    character_count: int
    engine: str | None = None
    parameters: dict[str, object] = field(default_factory=dict)
    warning: str | None = None


@dataclass(frozen=True)
class DocumentExtraction:
    source_path: Path
    sha256: str
    page_count: int
    pages: list[PageExtraction]
