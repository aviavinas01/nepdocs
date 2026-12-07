"""Create document registry tables."""

import sqlalchemy as sa
from alembic import op

revision = "20261207_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    document_status = sa.Enum(
        "active",
        "superseded",
        "repealed",
        "draft",
        "archived",
        "under_review",
        name="document_status",
    )
    document_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "documents",
        sa.Column("document_id", sa.String(length=36), primary_key=True),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("document_type", sa.String(length=100)),
        sa.Column("authority", sa.String(length=200)),
        sa.Column("language", sa.String(length=50)),
        sa.Column("publication_date", sa.Date()),
        sa.Column("effective_from", sa.Date()),
        sa.Column("effective_until", sa.Date()),
        sa.Column("fiscal_year", sa.String(length=20)),
        sa.Column("version", sa.String(length=100), nullable=False),
        sa.Column("status", document_status, nullable=False),
        sa.Column("source_url", sa.Text()),
        sa.Column("original_filename", sa.String(length=500), nullable=False),
        sa.Column("file_hash", sa.String(length=64), nullable=False),
        sa.Column(
            "ingestion_timestamp",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("metadata_note", sa.JSON()),
        sa.UniqueConstraint("file_hash", "version", name="uq_document_hash_version"),
    )
    op.create_index("ix_documents_status", "documents", ["status"])
    op.create_index("ix_documents_fiscal_year", "documents", ["fiscal_year"])
    op.create_index("ix_documents_file_hash", "documents", ["file_hash"])

    op.create_table(
        "document_relationships",
        sa.Column("relationship_id", sa.String(length=36), primary_key=True),
        sa.Column("source_document_id", sa.String(length=36), nullable=False),
        sa.Column("target_document_id", sa.String(length=36), nullable=False),
        sa.Column("relationship_type", sa.String(length=100), nullable=False),
        sa.Column("note", sa.Text()),
        sa.ForeignKeyConstraint(["source_document_id"], ["documents.document_id"]),
        sa.ForeignKeyConstraint(["target_document_id"], ["documents.document_id"]),
    )
    op.create_table(
        "document_audits",
        sa.Column("audit_id", sa.String(length=36), primary_key=True),
        sa.Column("document_id", sa.String(length=36), nullable=False),
        sa.Column(
            "changed_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("change", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], ["documents.document_id"]),
    )


def downgrade() -> None:
    op.drop_table("document_audits")
    op.drop_table("document_relationships")
    op.drop_index("ix_documents_file_hash", table_name="documents")
    op.drop_index("ix_documents_fiscal_year", table_name="documents")
    op.drop_index("ix_documents_status", table_name="documents")
    op.drop_table("documents")
    sa.Enum(name="document_status").drop(op.get_bind(), checkfirst=True)
