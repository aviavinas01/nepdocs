import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ingestion.pipeline import PdfExtractionPipeline


def main() -> None:
    source_dir = ROOT / "pdfs"
    output_path = ROOT / "data" / "processed" / "extraction-report.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report: list[dict[str, object]] = []
    pipeline = PdfExtractionPipeline()

    for source_path in sorted(source_dir.glob("*.pdf")):
        result = pipeline.extract(source_path)
        report.append(
            {
                "source_document": str(source_path),
                "sha256": result.sha256,
                "page_count": result.page_count,
                "pages": [
                    {
                        "page_number": page.page_number,
                        "extraction_method": page.method.value,
                        "ocr_engine": page.engine,
                        "parameters": page.parameters,
                        "character_count": page.character_count,
                        "warning": page.warning,
                    }
                    for page in result.pages
                ],
            }
        )

    output_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
