from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.documents import Document, DocumentAudit, DocumentRelationship, DocumentStatus


class DocumentRegistry:
    def register(
        self,
        session: Session,
        *,
        title: str,
        original_filename: str,
        file_hash: str,
        document_type: str | None = None,
        authority: str | None = None,
        language: str | None = None,
        publication_date: date | None = None,
        effective_from: date | None = None,
        effective_until: date | None = None,
        fiscal_year: str | None = None,
        version: str = "1",
        status: DocumentStatus = DocumentStatus.DRAFT,
        source_url: str | None = None,
        metadata_note: dict[str, Any] | None = None,
    ) -> tuple[Document, bool]:
        existing = session.scalar(
            select(Document).where(
                Document.file_hash == file_hash,
                Document.version == version,
            )
        )
        if existing is not None:
            return existing, False

        document = Document(
            title=title,
            document_type=document_type,
            authority=authority,
            language=language,
            publication_date=publication_date,
            effective_from=effective_from,
            effective_until=effective_until,
            fiscal_year=fiscal_year,
            version=version,
            status=status,
            source_url=source_url,
            original_filename=original_filename,
            file_hash=file_hash,
            metadata_note=metadata_note,
        )
        session.add(document)
        session.flush()
        session.add(
            DocumentAudit(
                document_id=document.document_id,
                change={"action": "registered", "version": version},
            )
        )
        session.commit()
        return document, True

    def update_metadata(
        self,
        session: Session,
        document: Document,
        changes: dict[str, Any],
    ) -> Document:
        allowed = {
            "title",
            "document_type",
            "authority",
            "language",
            "publication_date",
            "effective_from",
            "effective_until",
            "fiscal_year",
            "status",
            "source_url",
            "metadata_note",
        }
        before = {key: getattr(document, key) for key in changes if key in allowed}
        for key, value in changes.items():
            if key in allowed:
                setattr(document, key, value)
        session.add(
            DocumentAudit(
                document_id=document.document_id,
                change={"before": before, "after": changes},
            )
        )
        session.commit()
        session.refresh(document)
        return document

    def add_relationship(
        self,
        session: Session,
        *,
        source_document: Document,
        target_document: Document,
        relationship_type: str,
        note: str | None = None,
    ) -> DocumentRelationship:
        relationship = DocumentRelationship(
            source_document_id=source_document.document_id,
            target_document_id=target_document.document_id,
            relationship_type=relationship_type,
            note=note,
        )
        session.add(relationship)
        session.commit()
        session.refresh(relationship)
        return relationship
