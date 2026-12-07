from datetime import date

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    document_type: str | None = None
    authority: str | None = None
    language: str | None = None
    publication_date: date | None = None
    effective_from: date | None = None
    effective_until: date | None = None
    fiscal_year: str | None = None
    version: str = "1"
    status: str = "draft"
    source_url: str | None = None