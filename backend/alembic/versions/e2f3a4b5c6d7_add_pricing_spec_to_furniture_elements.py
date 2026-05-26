"""add pricing spec columns to catalog_furniture_elements

Revision ID: e2f3a4b5c6d7
Revises: f6a7b8c9d0e1
Create Date: 2026-05-07

"""
from alembic import op
import sqlalchemy as sa

revision = "e2f3a4b5c6d7"
down_revision = "f6a7b8c9d0e1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE catalog_furniture_elements ADD COLUMN IF NOT EXISTS item_code VARCHAR(50)")
    op.execute("ALTER TABLE catalog_furniture_elements ADD COLUMN IF NOT EXISTS pricing_type VARCHAR(20)")
    op.execute("ALTER TABLE catalog_furniture_elements ADD COLUMN IF NOT EXISTS measurement_formula VARCHAR(100)")
    op.execute("ALTER TABLE catalog_furniture_elements ADD COLUMN IF NOT EXISTS default_depth_ft FLOAT")
    op.execute("ALTER TABLE catalog_furniture_elements ADD COLUMN IF NOT EXISTS default_area_sqft FLOAT")


def downgrade() -> None:
    op.drop_column("catalog_furniture_elements", "default_area_sqft")
    op.drop_column("catalog_furniture_elements", "default_depth_ft")
    op.drop_column("catalog_furniture_elements", "measurement_formula")
    op.drop_column("catalog_furniture_elements", "pricing_type")
    op.drop_column("catalog_furniture_elements", "item_code")
