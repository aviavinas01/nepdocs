from pathlib import Path

import cv2
import numpy as np
import pymupdf
from app.ingestion.image_preprocessor import preprocess_for_ocr
from app.ingestion.normalizer import normalize_nepali_text
from app.ingestion.pdf_extractor import PdfInspector
from app.ingestion.pipeline import PdfExtractionPipeline


def test_normalizer_preserves_legal_numbers_and_unicode() -> None:
    source = " दफा ११(१)  \nनेपाल २०८३/०८४  !!! \n\n\nकर १०%"
    normalized = normalize_nepali_text(source)

    assert "दफा ११(१)" in normalized
    assert "२०८३/०८४" in normalized
    assert "१०%" in normalized
    assert "\n\n\n" not in normalized


def test_pdf_inspector_detects_text_and_empty_pages(tmp_path: Path) -> None:
    pdf_path = tmp_path / "mixed.pdf"
    document = pymupdf.open()
    document.new_page().insert_text((72, 72), "दफा ११ बमोजिम कर छुट २०८३/०८४")
    document.new_page()
    document.save(pdf_path)
    document.close()

    inspections = PdfInspector(minimum_text_characters=20).inspect(pdf_path)

    assert len(inspections) == 2
    assert inspections[0].needs_ocr is False
    assert inspections[1].needs_ocr is True


def test_pipeline_extracts_real_project_pdf() -> None:
    pdf_path = Path("pdfs/1_lqsfuy7.pdf").resolve()
    result = PdfExtractionPipeline().extract(pdf_path)

    assert result.page_count == 2
    assert result.sha256
    assert all(page.text_original for page in result.pages)
    assert all(page.text_normalized for page in result.pages)


def test_image_preprocessor_returns_grayscale_array() -> None:
    image = np.full((20, 30, 3), 200, dtype=np.uint8)
    success, encoded = cv2.imencode(".png", image)
    assert success

    processed = preprocess_for_ocr(encoded.tobytes(), grayscale=True)

    assert processed.shape == (20, 30)
