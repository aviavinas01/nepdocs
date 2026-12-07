from pydantic import BaseModel, Field


class EvaluationQuestion(BaseModel):
    id: str
    question: str
    language: str
    category: str
    fiscal_year: str | None = None
    expected_document_ids: list[str] = Field(default_factory=list)
    expected_section: str | None = None
    relevant_chunk_ids: list[str] = Field(default_factory=list)
    answerable: bool
    expected_evidence: str
