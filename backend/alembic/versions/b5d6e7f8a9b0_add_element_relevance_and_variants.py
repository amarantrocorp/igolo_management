"""add_element_relevance_and_variants

Revision ID: b5d6e7f8a9b0
Revises: a3c1d2e4f5b6
Create Date: 2026-05-02 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'b5d6e7f8a9b0'
down_revision: Union[str, None] = 'a3c1d2e4f5b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('catalog_furniture_elements', sa.Column('relevance_tier', sa.String(20), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('variant_group', sa.String(100), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('variant_label', sa.String(100), nullable=True))

    op.execute(sa.text(
        "UPDATE catalog_furniture_elements "
        "SET relevance_tier = CASE WHEN typical_qty >= 1 THEN 'ESSENTIAL' ELSE 'OPTIONAL' END"
    ))
    op.execute(sa.text(
        "UPDATE catalog_furniture_elements "
        "SET "
        "  variant_group = CASE "
        "    WHEN element_name ~ '.+ \\(.+\\)$' "
        "      THEN TRIM(SUBSTRING(element_name FROM '^(.+) \\(')) "
        "    ELSE element_name "
        "  END, "
        "  variant_label = CASE "
        "    WHEN element_name ~ '.+ \\(.+\\)$' "
        "      THEN TRIM(SUBSTRING(element_name FROM '\\((.+)\\)$')) "
        "    ELSE NULL "
        "  END"
    ))


def downgrade() -> None:
    op.drop_column('catalog_furniture_elements', 'variant_label')
    op.drop_column('catalog_furniture_elements', 'variant_group')
    op.drop_column('catalog_furniture_elements', 'relevance_tier')
