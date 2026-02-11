# ============================================
# File: hccvn-runtime/services/data-ingestion-service/alembic/versions/0001_init_ingestion_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): alembic, sqlalchemy, sqlalchemy.dialects
# Imports (VI): alembic, sqlalchemy, sqlalchemy.dialects
# Functions (EN): upgrade, downgrade
# Functions (VI): upgrade, downgrade
# Classes (EN): none
# Classes (VI): none
# Variables (EN): revision, down_revision, branch_labels, depends_on
# Variables (VI): revision, down_revision, branch_labels, depends_on
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Revision ID: 0001
Revises: (initial)
Create Date: 2026-01-03

EN: Initial migration - Create ingestion metadata and audit tables
VI: Di chuyển ban đầu - Tạo bảng siêu dữ liệu nhập và kiểm toán
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    EN: Create ingested_files and ingestion_audit tables with indexes
    VI: Tạo các bảng ingested_files và ingestion_audit
    """

    # Create ingested_files table
    op.create_table(
        "ingested_files",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False),
        sa.Column("source_ref", sa.String(255), nullable=True),
        sa.Column("owner_identifier", sa.String(255), nullable=True),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("checksum", sa.String(128), nullable=False),
        sa.Column("mime_type", sa.String(100), nullable=False),
        sa.Column("storage_path", sa.String(512), nullable=False),
        sa.Column("status", sa.String(50), nullable=False, server_default="received"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column("extracted_text", sa.Text, nullable=True),
        sa.Column("ai_result", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("ai_version", sa.String(50), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_type", "checksum", name="uq_ingest_source_checksum"),
    )

    # Create indexes on ingested_files
    op.create_index("ix_ingested_files_created_at", "ingested_files", ["created_at"])
    op.create_index("ix_ingested_files_source_type", "ingested_files", ["source_type"])
    op.create_index("ix_ingested_files_status", "ingested_files", ["status"])
    op.create_index("ix_ingested_files_dedup", "ingested_files", ["source_type", "checksum"])
    op.create_index("ix_ingested_files_owner", "ingested_files", ["owner_identifier"])

    # Create ingestion_audit table (append-only)
    op.create_table(
        "ingestion_audit",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_type", sa.String(32), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("ingestion_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False),
        sa.Column("source_path", sa.String(1024), nullable=False),
        sa.Column("filename", sa.String(1024), nullable=False),
        sa.Column("bytes_processed", sa.Integer, nullable=True),
        sa.Column("duration_ms", sa.Integer, nullable=True),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("message", sa.Text, nullable=True),
        sa.Column("context", postgresql.JSON(astext_type=sa.Text()), nullable=True, server_default="{}"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create indexes on ingestion_audit
    op.create_index("ix_ingestion_audit_user_id", "ingestion_audit", ["user_id"])
    op.create_index("ix_ingestion_audit_created_at", "ingestion_audit", ["created_at"])
    op.create_index("ix_ingestion_audit_ingestion_id", "ingestion_audit", ["ingestion_id"])
    op.create_index("ix_ingestion_audit_event_type", "ingestion_audit", ["event_type"])
    op.create_index("ix_ingestion_audit_status", "ingestion_audit", ["status"])
    op.create_index("ix_ingestion_audit_user_created", "ingestion_audit", ["user_id", "created_at"])
    op.create_index("ix_ingestion_audit_ingestion_event", "ingestion_audit", ["ingestion_id", "event_type"])


def downgrade() -> None:
    """
    EN: Drop ingestion tables and indexes
    VI: Xóa các bảng và chỉ mục nhập
    """
    # Drop indexes
    op.drop_index("ix_ingestion_audit_ingestion_event", "ingestion_audit")
    op.drop_index("ix_ingestion_audit_user_created", "ingestion_audit")
    op.drop_index("ix_ingestion_audit_status", "ingestion_audit")
    op.drop_index("ix_ingestion_audit_event_type", "ingestion_audit")
    op.drop_index("ix_ingestion_audit_ingestion_id", "ingestion_audit")
    op.drop_index("ix_ingestion_audit_created_at", "ingestion_audit")
    op.drop_index("ix_ingestion_audit_user_id", "ingestion_audit")

    op.drop_index("ix_ingestion_metadata_language", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_dedup", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_batch_id", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_user_created", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_confidence_score", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_status", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_source_type", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_created_at", "ingestion_metadata")
    op.drop_index("ix_ingestion_metadata_user_id", "ingestion_metadata")

    # Drop tables
    op.drop_table("ingestion_audit")
    op.drop_table("ingestion_metadata")