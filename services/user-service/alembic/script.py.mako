"""
Mako template for Alembic migration files
EN: Template used by Alembic to generate migration files
VI: Mẫu được sử dụng bởi Alembic để tạo tệp di chuyển
"""

# mako template for genautomigration.

"""${message}

EN: ${message}
VI: ${message}

Revision ID: ${up_revision}
Revises: ${down_revision}
Create Date: ${create_date}
"""

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# EN: revision identifiers, used by Alembic
# VI: các định danh revision, được sử dụng bởi Alembic
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    """
    EN: Upgrade database schema
    VI: Nâng cấp schema cơ sở dữ liệu
    """
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """
    EN: Downgrade database schema
    VI: Hạ cấp schema cơ sở dữ liệu
    """
    ${downgrades if downgrades else "pass"}
