"""Add catalog_item_addons table and seed Foyer shoe-rack add-ons.

Revision ID: k5l6m7n8o9p0
Revises: j4k5l6m7n8o9
Create Date: 2026-05-17

Add-ons seeded for Shoe Rack (all 5 variants share the same item-level add-ons):
  Extra drawer      each       ₹4500  / ₹6500  / ₹9500  / ₹14000
  Lock              each       ₹1200  / ₹1500  / ₹2000  / ₹2500
  Profile light     running ft ₹850   / ₹1200  / ₹1800  / ₹2800
  Sensor light      each       ₹1500  / ₹2200  / ₹3000  / ₹3500
  Soft-close upgrade each      ₹18000 (same across tiers — already premium)
  Extra shelf       each       ₹1200  / ₹1500  / ₹2000  / ₹2500
"""

from alembic import op

revision = "k5l6m7n8o9p0"
down_revision = "j4k5l6m7n8o9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Create the table
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS catalog_item_addons (
            id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            room_item_id     TEXT        NOT NULL,
            addon_name       TEXT        NOT NULL,
            description      TEXT,
            unit             TEXT        NOT NULL DEFAULT 'each',
            essential_price  NUMERIC(12,2),
            standard_price   NUMERIC(12,2),
            premium_price    NUMERIC(12,2),
            luxury_price     NUMERIC(12,2),
            display_order    INTEGER,
            is_active        BOOLEAN     NOT NULL DEFAULT TRUE,
            created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at       TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_catalog_item_addons_room_item_id "
        "ON catalog_item_addons (room_item_id)"
    )

    # 2. Seed Shoe Rack add-ons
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
                RAISE NOTICE 'Shoe Rack item not found — skipping addon seed';
                RETURN;
            END IF;

            INSERT INTO catalog_item_addons
                (id, room_item_id, addon_name, description, unit,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), shoe_id::TEXT,
                 'Extra drawer',       'Additional pull-out shoe drawer.',
                 'each',       4500,  6500,  9500, 14000, 1, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT,
                 'Lock',               'Key lock / combination lock for cabinet.',
                 'each',       1200,  1500,  2000,  2500, 2, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT,
                 'Profile light',      'LED profile light strip inside rack.',
                 'running ft',  850,  1200,  1800,  2800, 3, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT,
                 'Sensor light',       'Motion-sensor LED light for interior.',
                 'each',       1500,  2200,  3000,  3500, 4, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT,
                 'Soft-close upgrade', 'Upgrade all hinges to soft-close mechanism.',
                 'each',      18000, 18000, 18000, 18000, 5, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT,
                 'Extra shelf',        'Additional fixed or adjustable shelf.',
                 'each',       1200,  1500,  2000,  2500, 6, TRUE, now(), now());
        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_item_addons
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items
            WHERE  room_ref_id = 'FOYER' AND item_name = 'Shoe Rack'
        )
        """
    )
    op.execute("DROP TABLE IF EXISTS catalog_item_addons")
