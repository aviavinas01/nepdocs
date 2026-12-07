import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ingestion.chunker import LegalDocumentChunker
from app.ingestion.pipeline import PdfExtractionPipeline


def main() -> None:
    source_path = ROOT / "pdfs" / "1_lqsfuy7.pdf"
    extraction = PdfExtractionPipeline().extract(source_path)
    chunks = LegalDocumentChunker().chunk_pages(
        document_id=extraction.sha256,
        document_version="1",
        pages=extraction.pages,
    )
    payload = [
        {
            "chunk_id": chunk.chunk_id,
            "chapter": chunk.chapter,
            "section": chunk.section,
            "subsection": chunk.subsection,
            "clause": chunk.clause,
            "page_start": chunk.page_start,
            "page_end": chunk.page_end,
            "character_count": len(chunk.text_original),
            "preview": chunk.text_original[:240],
        }
        for chunk in chunks
    ]
    output_path = ROOT / "data" / "processed" / "chunk-inspection.json"
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(payload)} chunks to {output_path}")


if __name__ == "__main__":
    main()
