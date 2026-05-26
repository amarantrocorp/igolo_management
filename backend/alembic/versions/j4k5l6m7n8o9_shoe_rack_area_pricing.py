"""Update Shoe Rack variants: AREA pricing with default dimensions.

Revision ID: j4k5l6m7n8o9
Revises: i3j4k5l6m7n8
Create Date: 2026-05-17

Changes:
  - pricing_type  : FIXED  → AREA
  - default_width_ft / default_height_ft set so default area matches:
      Basic shoe rack         → 4 × 3   = 12 sqft
      Shoe rack with seat     → 4 × 3.5 = 14 sqft
      Tall shoe rack          → 4 × 4   = 16 sqft
      Shoe rack with mirror   → 4 × 3.5 = 14 sqft
      Ventilated shoe cabinet → 4 × 3.5 = 14 sqft

  Prices stored are "total cost at default area", so cost scales as:
      displayed_price = stored_price × (user_area / default_area)
  which is equivalent to:  rate_per_sqft × user_area
"""

from alembic import op

revision = "j4k5l6m7n8o9"
down_revision = "i3j4k5l6m7n8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        DO $$
        DECLARE
            shoe_id UUID;
        BEGIN
            SELECT id INTO shoe_id
            FROM   catalog_room_items
            WHERE  room_ref_id = 'FOYER' AND item_name = 'Shoe Rack'
            LIMIT  1;

            IF shoe_id IS NULL THEN
                RAISE NOTICE 'Shoe Rack item not found — skipping';
                RETURN;
            END IF;

            -- Basic shoe rack: 4 × 3 ft = 12 sqft
            UPDATE catalog_room_item_variants
            SET    pricing_type       = 'AREA',
                   default_width_ft   = 4,
                   default_height_ft  = 3,
                   updated_at         = now()
            WHERE  room_item_id = shoe_id::TEXT
              AND  variant_name = 'Basic shoe rack';

            -- Shoe rack with seat: 4 × 3.5 ft = 14 sqft
            UPDATE catalog_room_item_variants
            SET    pricing_type       = 'AREA',
                   default_width_ft   = 4,
                   default_height_ft  = 3.5,
                   updated_at         = now()
            WHERE  room_item_id = shoe_id::TEXT
              AND  variant_name = 'Shoe rack with seat';

            -- Tall shoe rack: 4 × 4 ft = 16 sqft
            UPDATE catalog_room_item_variants
            SET    pricing_type       = 'AREA',
                   default_width_ft   = 4,
                   default_height_ft  = 4,
                   updated_at         = now()
            WHERE  room_item_id = shoe_id::TEXT
              AND  variant_name = 'Tall shoe rack';

            -- Shoe rack with mirror: 4 × 3.5 ft = 14 sqft
            UPDATE catalog_room_item_variants
            SET    pricing_type       = 'AREA',
                   default_width_ft   = 4,
                   default_height_ft  = 3.5,
                   updated_at         = now()
            WHERE  room_item_id = shoe_id::TEXT
              AND  variant_name = 'Shoe rack with mirror';

            -- Ventilated shoe cabinet: 4 × 3.5 ft = 14 sqft
            UPDATE catalog_room_item_variants
            SET    pricing_type       = 'AREA',
                   default_width_ft   = 4,
                   default_height_ft  = 3.5,
                   updated_at         = now()
            WHERE  room_item_id = shoe_id::TEXT
              AND  variant_name = 'Ventilated shoe cabinet';
        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        UPDATE catalog_room_item_variants
        SET    pricing_type      = 'FIXED',
               default_width_ft  = NULL,
               default_height_ft = NULL,
               updated_at        = now()
        WHERE  room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items
            WHERE  room_ref_id = 'FOYER' AND item_name = 'Shoe Rack'
        );
        """
    )
