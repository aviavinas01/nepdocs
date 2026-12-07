import shutil
from pathlib import Path

import pymupdf
import pytesseract

from app.ingestion.image_preprocessor import preprocess_for_ocr

DEFAULT_TESSERACT_PATH = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")


class TesseractOcr:
    def __init__(
        self,
        executable: Path | None = None,
        languages: str = "eng+nep",
        dpi: int = 300,
    ) -> None:
        resolved = executable or shutil.which("tesseract")
        if resolved is None and DEFAULT_TESSERACT_PATH.exists():
            resolved = str(DEFAULT_TESSERACT_PATH)
        if resolved is None:
            raise RuntimeError("Tesseract executable was not found.")
        pytesseract.pytesseract.tesseract_cmd = str(resolved)
        self.languages = languages
        self.dpi = dpi

    def extract_page(self, page: pymupdf.Page) -> tuple[str, str | None]:
        pixmap = page.get_pixmap(dpi=self.dpi, alpha=False)
        try:
            image = preprocess_for_ocr(pixmap.tobytes("png"))
            text = pytesseract.image_to_string(image, lang=self.languages)
        except pytesseract.TesseractError as exc:
            return "", str(exc)
        if not text.strip():
            return "", "OCR returned no text."
        return text, None