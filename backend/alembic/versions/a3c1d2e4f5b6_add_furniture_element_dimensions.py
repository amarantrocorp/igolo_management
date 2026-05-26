"""add_furniture_element_dimensions

Revision ID: a3c1d2e4f5b6
Revises: 130d5e9f53e7
Create Date: 2026-04-30 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'a3c1d2e4f5b6'
down_revision: Union[str, None] = '130d5e9f53e7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('catalog_furniture_elements', sa.Column('work_category', sa.String(50), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('default_length_ft', sa.Float(), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('default_width_ft', sa.Float(), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('default_height_ft', sa.Float(), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('default_unit', sa.String(20), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('default_material', sa.String(100), nullable=True))
    op.add_column('catalog_furniture_elements', sa.Column('default_finish', sa.String(100), nullable=True))


def downgrade() -> None:
    op.drop_column('catalog_furniture_elements', 'default_finish')
    op.drop_column('catalog_furniture_elements', 'default_material')
    op.drop_column('catalog_furniture_elements', 'default_unit')
    op.drop_column('catalog_furniture_elements', 'default_height_ft')
    op.drop_column('catalog_furniture_elements', 'default_width_ft')
    op.drop_column('catalog_furniture_elements', 'default_length_ft')
    op.drop_column('catalog_furniture_elements', 'work_category')
