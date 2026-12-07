from app.retrieval.bm25 import BM25Retriever
from app.retrieval.filters import build_applicability_filter
from app.retrieval.hybrid import reciprocal_rank_fusion
from app.retrieval.query_processor import QueryProcessor


def test_query_processor_handles_mixed_nepali_english_and_fiscal_year() -> None:
    result = QueryProcessor().process(
        "2083/84 Income tax दफा ११"
    )

    assert result.language == "mixed"
    assert result.fiscal_year == "2083/84"
    assert result.section_number == "११"
    assert "Income" in result.keywords


def test_bm25_retrieves_exact_nepali_legal_term() -> None:
    documents = [
        {"text_normalized": "आयकर दफा ११ छुट"},
        {"text_normalized": "मजदुरी कर कट्टी"},
    ]
    retriever = BM25Retriever(documents)

    results = retriever.search("दफा ११", limit=2)

    assert results[0][0] == 0


def test_rrf_combines_dense_and_bm25_rankings() -> None:
    fused = reciprocal_rank_fusion(
        dense_indices=[1, 0, 2],
        bm25_indices=[0, 1, 3],
        k=60,
    )

    assert fused[0][0] in {0, 1}
    assert len(fused) == 4


def test_applicability_filter_contains_verified_fiscal_year() -> None:
    filter_object = build_applicability_filter(
        fiscal_year="2083/84",
        document_status="active",
    )

    assert filter_object is not None
    assert len(filter_object.must) == 2
