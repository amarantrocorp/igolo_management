"""add_flat_to_propertytype_enum

Revision ID: da929b66dc7c
Revises: c1e2f3a4b5c6
Create Date: 2026-05-07 20:55:44.866383

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'da929b66dc7c'
down_revision: Union[str, None] = 'c1e2f3a4b5c6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE propertytype ADD VALUE IF NOT EXISTS 'FLAT'")


def downgrade() -> None:
    # PostgreSQL does not support removing enum values; no-op
    pass
