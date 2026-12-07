import json

from app.generation.generator import GroundedGenerator


class FakeProvider:
    def __init__(self, raw: str) -> None:
        self.raw = raw

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        assert "Only" not in system_prompt or "retrieved" in system_prompt
        assert "दफा" in user_prompt
        return self.raw


def test_generator_refuses_when_no_evidence() -> None:
    provider = FakeProvider("{}")
    result = GroundedGenerator(provider).generate("आयकर दफा?", [])

    assert result.evidence_status == "insufficient"
    assert result.citations == []
    assert "No legal" in " ".join(result.limitations)


def test_generator_rejects_citation_not_in_retrieved_chunks() -> None:
    raw = json.dumps(
        {
            "answer": "दफा ११ अनुसार छुट उपलब्ध छ।",
            "fiscal_year": "2083/84",
            "citations": [
                {
                    "document_id": "fake",
                    "document_title": "Fake",
                    "chunk_id": "unknown-chunk",
                    "section": "११",
                    "subsection": None,
                    "page": 1,
                    "source_url": None,
                }
            ],
            "claims": [],
            "evidence_status": "sufficient",
            "limitations": [],
        },
        ensure_ascii=False,
    )
    result = GroundedGenerator(FakeProvider(raw)).generate(
        "आयकर दफा ११?",
        [
            {
                "chunk_id": "real-chunk",
                "document_id": "doc-1",
                "document_title": "Income Tax Act",
                "section": "११",
                "page_start": 3,
                "page_end": 4,
                "text_original": "दफा ११ बमोजिम...",
            }
        ],
    )

    assert result.evidence_status == "insufficient"
    assert result.citations == []


def test_generator_validates_page_and_source_against_retrieved_chunk() -> None:
    raw = json.dumps(
        {
            "answer": "दफा ११ मा छुटको प्रावधान छ।",
            "fiscal_year": "2083/84",
            "citations": [
                {
                    "document_id": "wrong",
                    "document_title": "wrong",
                    "chunk_id": "real-chunk",
                    "section": "wrong",
                    "subsection": None,
                    "page": 99,
                    "source_url": None,
                }
            ],
            "claims": [
                {"claim": "छुटको प्रावधान छ", "citation_chunk_ids": ["real-chunk"]}
            ],
            "evidence_status": "sufficient",
            "limitations": [],
        },
        ensure_ascii=False,
    )
    result = GroundedGenerator(FakeProvider(raw)).generate(
        "दफा ११?",
        [
            {
                "chunk_id": "real-chunk",
                "document_id": "doc-1",
                "document_title": "Income Tax Act",
                "section": "११",
                "page_start": 3,
                "page_end": 4,
                "source_url": "https://example.test/act.pdf",
                "text_original": "दफा ११ बमोजिम...",
            }
        ],
    )

    assert result.evidence_status == "sufficient"
    assert result.citations[0].document_id == "doc-1"
    assert result.citations[0].section == "११"
    assert result.citations[0].page is None
