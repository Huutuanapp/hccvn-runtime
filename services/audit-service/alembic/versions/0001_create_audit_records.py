# ============================================
# File: hccvn-runtime/services/audit-service/alembic/versions/0001_create_audit_records.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): alembic, sqlalchemy
# Imports (VI): alembic, sqlalchemy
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
Migration: create audit_records table

EN:
- Create immutable audit table
- Add indexes for query performance

VI:
- Tạo bảng audit bất biến
- Thêm index để tối ưu truy vấn
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_create_audit_records"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "audit_records",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("trace_id", sa.String(), nullable=False),
        sa.Column("source_service", sa.String(), nullable=False),
        sa.Column("action", sa.String(), nullable=False),
        sa.Column("input_data", sa.JSON(), nullable=False),
        sa.Column("decision", sa.JSON(), nullable=False),
        sa.Column("explanation", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    # Index for trace-based queries
    op.create_index(
        "ix_audit_records_trace_id",
        "audit_records",
        ["trace_id"]
    )

    # Index for time-based queries
    op.create_index(
        "ix_audit_records_created_at",
        "audit_records",
        ["created_at"]
    )


def downgrade():
    op.drop_index("ix_audit_records_created_at", table_name="audit_records")
    op.drop_index("ix_audit_records_trace_id", table_name="audit_records")
    op.drop_table("audit_records")