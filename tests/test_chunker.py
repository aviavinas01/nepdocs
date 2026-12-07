from types import SimpleNamespace

from app.ingestion.chunker import LegalDocumentChunker


def test_chunker_preserves_nepali_section_hierarchy() -> None:
    pages = [
        SimpleNamespace(
            page_number=1,
            text_original="अध्याय ३\nदफा ११\n११(१)(क) कर छुट\n१० प्रतिशतको सीमा",
        )
    ]

    chunks = LegalDocumentChunker().chunk_pages(
        "doc-1",
        "1",
        pages,
        language="ne",
        fiscal_year="2083/84",
    )

    assert chunks
    assert all(chunk.document_id == "doc-1" for chunk in chunks)
    assert any(chunk.chapter == "३" for chunk in chunks)
    assert any(chunk.section == "११" for chunk in chunks)
    assert any(chunk.subsection == "१" for chunk in chunks)
    assert any(chunk.clause == "क" for chunk in chunks)


def test_chunker_splits_large_section_and_preserves_page_range() -> None:
    text = ("दफा ८\n" + "कर सम्बन्धी विवरण\n\n" * 400)
    pages = [SimpleNamespace(page_number=7, text_original=text)]

    chunks = LegalDocumentChunker(
        target_characters=500,
        overlap_characters=50,
    ).chunk_pages("doc-2", "2", pages)

    assert len(chunks) > 1
    assert all(chunk.page_start == 7 and chunk.page_end == 7 for chunk in chunks)
    assert all(chunk.section == "८" for chunk in chunks)
