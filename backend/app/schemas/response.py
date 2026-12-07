from pydantic import BaseModel, Field


class Citation(BaseModel):
    document_id: str
    document_title: str
    chunk_id: str
    section: str | None = None
    subsection: str | None = None
    page: int | None = None
    source_url: str | None = None


class Claim(BaseModel):
    claim: str
    citation_chunk_ids: list[str] = Field(default_factory=list)


class GroundedAnswer(BaseModel):
    answer: str
    fiscal_year: str | None = None
    citations: list[Citation] = Field(default_factory=list)
    claims: list[Claim] = Field(default_factory=list)
    evidence_status: str
    limitations: list[str] = Field(default_factory=list)