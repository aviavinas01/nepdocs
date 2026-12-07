from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.database.postgres import Base
from app.documents.registry import DocumentRegistry
from app.models.documents import Document, DocumentAudit, DocumentRelationship


def build_session():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_duplicate_hash_version_is_detected() -> None:
    with build_session() as session:
        registry = DocumentRegistry()
        first, created = registry.register(
            session,
            title="Income Tax Act",
            original_filename="act.pdf",
            file_hash="a" * 64,
            fiscal_year="2083/84",
        )
        duplicate, created_again = registry.register(
            session,
            title="Income Tax Act",
            original_filename="act.pdf",
            file_hash="a" * 64,
            fiscal_year="2083/84",
        )

        assert created is True
        assert created_again is False
        assert duplicate.document_id == first.document_id


def test_metadata_update_preserves_audit_history() -> None:
    with build_session() as session:
        registry = DocumentRegistry()
        document, _ = registry.register(
            session,
            title="Unknown title",
            original_filename="finance.pdf",
            file_hash="b" * 64,
        )

        updated = registry.update_metadata(
            session,
            document,
            {"title": "Finance Act 2083", "authority": "Nepal Gazette"},
        )
        audits = session.scalars(
            select(DocumentAudit).where(DocumentAudit.document_id == document.document_id)
        ).all()

        assert updated.title == "Finance Act 2083"
        assert updated.authority == "Nepal Gazette"
        assert len(audits) == 2


def test_relationship_links_document_versions() -> None:
    with build_session() as session:
        registry = DocumentRegistry()
        original, _ = registry.register(
            session,
            title="Act",
            original_filename="act-v1.pdf",
            file_hash="c" * 64,
            version="1",
        )
        amendment, _ = registry.register(
            session,
            title="Act",
            original_filename="act-v2.pdf",
            file_hash="d" * 64,
            version="2",
        )

        relationship = registry.add_relationship(
            session,
            source_document=amendment,
            target_document=original,
            relationship_type="amends",
        )
        stored = session.scalar(
            select(DocumentRelationship).where(
                DocumentRelationship.relationship_id == relationship.relationship_id
            )
        )

        assert stored is not None
        assert session.scalar(select(Document).where(Document.version == "1")).title == "Act"
