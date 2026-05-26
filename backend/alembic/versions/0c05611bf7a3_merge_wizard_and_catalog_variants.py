"""merge_wizard_and_catalog_variants

Revision ID: 0c05611bf7a3
Revises: 77054809b5fa, b5d6e7f8a9b0
Create Date: 2026-05-02 20:34:43.173598

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0c05611bf7a3'
down_revision: Union[str, None] = ('77054809b5fa', 'b5d6e7f8a9b0')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
