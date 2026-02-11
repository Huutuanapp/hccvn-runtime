"""${message}

EN: ${message}
VI: ${message}

Revises:
    ${down_revision}

Create Date: ${create_date}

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
    """
    EN: Upgrade migration
    VI: Di chuyển nâng cấp
    """
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """
    EN: Downgrade migration
    VI: Di chuyển giảm cấp
    """
    ${downgrades if downgrades else "pass"}
