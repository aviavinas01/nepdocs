import enum
import uuid
from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.postgres import Base


class DocumentStatus(enum.StrEnum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    REPEALED = "repealed"
    DRAFT = "draft"
    ARCHIVED = "archived"
    UNDER_REVIEW = "under_review"


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = (
        UniqueConstraint("file_hash", "version", name="uq_document_hash_version"),
        Index("ix_documents_status", "status"),
        Index("ix_documents_fiscal_year", "fiscal_year"),
    )

    document_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    title: Mapped[str] = mapped_column(String(500))
    document_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    authority: Mapped[str | None] = mapped_column(String(200), nullable=True)
    language: Mapped[str | None] = mapped_column(String(50), nullable=True)
    publication_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    effective_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    effective_until: Mapped[date | None] = mapped_column(Date, nullable=True)
    fiscal_year: Mapped[str | None] = mapped_column(String(20), nullable=True)
    version: Mapped[str] = mapped_column(String(100), default="1")
    status: Mapped[DocumentStatus] = mapped_column(
        Enum(DocumentStatus, name="document_status"),
        default=DocumentStatus.DRAFT,
        nullable=False,
    )
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_filename: Mapped[str] = mapped_column(String(500))
    file_hash: Mapped[str] = mapped_column(String(64), index=True)
    ingestion_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    metadata_note: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    relationships_from: Mapped[list["DocumentRelationship"]] = relationship(
        foreign_keys="DocumentRelationship.source_document_id",
        back_populates="source_document",
        cascade="all, delete-orphan",
    )
    relationships_to: Mapped[list["DocumentRelationship"]] = relationship(
        foreign_keys="DocumentRelationship.target_document_id",
        back_populates="target_document",
    )
    audits: Mapped[list["DocumentAudit"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
    )


class DocumentRelationship(Base):
    __tablename__ = "document_relationships"

    relationship_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    source_document_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("documents.document_id"),
        nullable=False,
    )
    target_document_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("documents.document_id"),
        nullable=False,
    )
    relationship_type: Mapped[str] = mapped_column(String(100), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    source_document: Mapped[Document] = relationship(
        foreign_keys=[source_document_id],
        back_populates="relationships_from",
    )
    target_document: Mapped[Document] = relationship(
        foreign_keys=[target_document_id],
        back_populates="relationships_to",
    )


class DocumentAudit(Base):
    __tablename__ = "document_audits"

    audit_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    document_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("documents.document_id"),
        nullable=False,
    )
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    change: Mapped[dict] = mapped_column(JSON, nullable=False)

    document: Mapped[Document] = relationship(back_populates="audits")
