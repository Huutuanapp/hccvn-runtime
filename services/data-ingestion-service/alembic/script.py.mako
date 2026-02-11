"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

EN: Alembic migration template (bilingual support)
VI: Mẫu di chuyển Alembic (hỗ trợ hai ngôn ngữ)
"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    """EN: Run upgrade migration; VI: Chạy nâng cấp"""
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """EN: Run downgrade migration; VI: Chạy hạ cấp"""
    ${downgrades if downgrades else "pass"}
