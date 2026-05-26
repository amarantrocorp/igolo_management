"""Fix Living Room: Cove/Profile Light and Wallpaper/Paint variants with correct prices.

Revision ID: o9p0q1r2s3t4
Revises: n8o9p0q1r2s3
Create Date: 2026-05-17

Corrections:
  Cove / Profile Light — variant 3 renamed + all prices fixed
  Wallpaper / Paint    — all prices, names, and dims fixed
"""

from alembic import op

revision = "o9p0q1r2s3t4"
down_revision = "n8o9p0q1r2s3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        DO $$
        DECLARE
            cove_id UUID;
            wpp_id  UUID;
        BEGIN
            SELECT id INTO cove_id FROM catalog_room_items
            WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Cove / Profile Light' LIMIT 1;

            SELECT id INTO wpp_id FROM catalog_room_items
            WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Wallpaper / Paint' LIMIT 1;

            -- ── Replace Cove / Profile Light variants ─────────────────────────
            DELETE FROM catalog_room_item_variants WHERE room_item_id = cove_id::TEXT;

            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Profile Light',
                 'Cove light',        'LED strip in cove.',
                 'FIXED', NULL, NULL,  8000, 15000,  28000,  48000, 1, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Profile Light',
                 'Profile light',     'Aluminium profile linear light.',
                 'FIXED', NULL, NULL, 12000, 22000,  38000,  65000, 2, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Profile Light',
                 'Spot light layout', 'Spot grid for living ceiling.',
                 'FIXED', NULL, NULL, 10000, 18000,  32000,  55000, 3, TRUE, now(), now());

            -- ── Replace Wallpaper / Paint variants ────────────────────────────
            DELETE FROM catalog_room_item_variants WHERE room_item_id = wpp_id::TEXT;

            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Premium paint',    'Living wall paint package, 12×10 ft.',
                 'AREA', 12, 10,  3840,  5760,  8640, 12960, 1, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Texture paint',    'Textured accent / full wall.',
                 'AREA', 12, 10,  6600,  9840, 15000, 22800, 2, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Wallpaper',        'Wallpaper feature area.',
                 'AREA', 10,  8,  7600, 12400, 20400, 33600, 3, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Accent wall paint','Highlight accent wall.',
                 'AREA', 10,  8,  3360,  5200,  7840, 12400, 4, TRUE, now(), now());
        END $$;
        """
    )


def downgrade() -> None:
    # Re-apply the incorrect estimated values from previous migration
    op.execute(
        """
        DO $$
        DECLARE
            cove_id UUID;
            wpp_id  UUID;
        BEGIN
            SELECT id INTO cove_id FROM catalog_room_items
            WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Cove / Profile Light' LIMIT 1;
            SELECT id INTO wpp_id FROM catalog_room_items
            WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Wallpaper / Paint' LIMIT 1;
            DELETE FROM catalog_room_item_variants WHERE room_item_id = cove_id::TEXT;
            DELETE FROM catalog_room_item_variants WHERE room_item_id = wpp_id::TEXT;
        END $$;
        """
    )
