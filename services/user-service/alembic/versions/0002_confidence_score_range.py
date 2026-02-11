# ============================================
# File: hccvn-runtime/services/user-service/alembic/versions/0002_confidence_score_range.py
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
0002_confidence_score_range

EN: Add check constraint to bound ai_learning_states.confidence_score between 0 and 1.
VI: Thêm ràng buộc kiểm tra để giới hạn ai_learning_states.confidence_score trong khoảng 0 đến 1.

Revision ID: 0002_confidence_score_range
Revises: 0001_init_user_service
Create Date: 2026-01-03 00:15:00
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0002_confidence_score_range"
down_revision = "0001_init_user_service"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # EN: Add check constraint to enforce confidence score range 0.0-1.0
    # VI: Thêm ràng buộc để đảm bảo confidence_score nằm trong 0.0-1.0
    op.create_check_constraint(
        "ck_ai_confidence_score_range",
        "ai_learning_states",
        "confidence_score >= 0.0 AND confidence_score <= 1.0",
    )


def downgrade() -> None:
    # EN: Remove the check constraint
    # VI: Gỡ ràng buộc kiểm tra
    op.drop_constraint(
        "ck_ai_confidence_score_range",
        "ai_learning_states",
        type_="check",
    )