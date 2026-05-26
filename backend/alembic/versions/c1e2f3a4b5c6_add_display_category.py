"""add_display_category

Revision ID: c1e2f3a4b5c6
Revises: 0c05611bf7a3
Create Date: 2026-05-02 11:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'c1e2f3a4b5c6'
down_revision: Union[str, None] = '0c05611bf7a3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('catalog_furniture_elements', sa.Column('display_category', sa.String(20), nullable=True))
    op.execute(sa.text(
        "UPDATE catalog_furniture_elements "
        "SET display_category = CASE "
        "  WHEN variant_group ILIKE '%upholstery%' "
        "    OR variant_group ILIKE '%wall panel%' "
        "    OR variant_group ILIKE '%wallpaper%' "
        "    OR variant_group ILIKE '%wall mural%' "
        "    OR variant_group ILIKE '%tv panel%' "
        "    OR variant_group ILIKE '%feature wall%' "
        "    OR variant_group ILIKE '%pinboard%' "
        "    OR variant_group ILIKE '%acoustic%' "
        "    OR variant_group ILIKE '%fluted%' "
        "    OR variant_group ILIKE '%glass writing%' "
        "    THEN 'WALL' "
        "  WHEN variant_group ILIKE '%mirror%' "
        "    AND variant_group NOT ILIKE '%wardrobe%' "
        "    THEN 'WALL' "
        "  WHEN variant_group ILIKE '%ceiling%' "
        "    OR variant_group ILIKE '%chandelier%' "
        "    OR variant_group ILIKE '%cove light%' "
        "    OR variant_group ILIKE '%starlight%' "
        "    OR variant_group ILIKE '%fairy light%' "
        "    OR variant_group ILIKE '%drape ceil%' "
        "    THEN 'CEILING' "
        "  WHEN variant_group ILIKE '%light%' "
        "    OR variant_group ILIKE '%lamp%' "
        "    OR variant_group ILIKE '%pendant%' "
        "    OR variant_group ILIKE '%led profile%' "
        "    OR variant_group ILIKE '%track light%' "
        "    THEN 'LIGHTING' "
        "  WHEN variant_group ILIKE '%sofa%' "
        "    OR variant_group ILIKE '%recliner%' "
        "    OR variant_group ILIKE '%ottoman%' "
        "    OR variant_group ILIKE '%lounge%' "
        "    OR variant_group ILIKE '%bench seating%' "
        "    THEN 'SEATING' "
        "  WHEN variant_group ILIKE '%bed%' "
        "    AND variant_group NOT ILIKE '%cabinet%' "
        "    AND variant_group NOT ILIKE '%storage%' "
        "    AND variant_group NOT ILIKE '%unit%' "
        "    THEN 'SEATING' "
        "  WHEN variant_group ILIKE '%floor%' "
        "    OR variant_group ILIKE '%parquet%' "
        "    OR variant_group ILIKE '%vitrified%' "
        "    OR variant_group ILIKE '%deck%' "
        "    THEN 'FLOORING' "
        "  WHEN variant_group ILIKE '%table%' "
        "    OR variant_group ILIKE '%desk%' "
        "    OR variant_group ILIKE '%counter%' "
        "    OR variant_group ILIKE '%island%' "
        "    OR variant_group ILIKE '%workstation%' "
        "    THEN 'SURFACE' "
        "  ELSE 'STORAGE' "
        "END"
    ))


def downgrade() -> None:
    op.drop_column('catalog_furniture_elements', 'display_category')
