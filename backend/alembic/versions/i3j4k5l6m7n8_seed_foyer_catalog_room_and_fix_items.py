"""Seed Foyer into catalog_rooms and fix room items/variants with correct room_ref_id.

Revision ID: i3j4k5l6m7n8
Revises: h2i3j4k5l6m7
Create Date: 2026-05-17

The previous Foyer seed (h2i3j4k5l6m7) was silently skipped because
catalog_rooms had no row for Foyer. This migration:
  1. Inserts Foyer into catalog_rooms (catalog_ref_id = 'FOYER')
  2. Removes any partial Foyer data left in catalog_room_items
  3. Re-inserts all 8 items and 36 variants with room_ref_id = 'FOYER'
"""

from alembic import op

revision = "i3j4k5l6m7n8"
down_revision = "h2i3j4k5l6m7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Ensure Foyer exists in catalog_rooms
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'FOYER', 'Foyer', 'Entry', 20, 80,
             'Entry / foyer space of the home.', now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    # 2. Clear any stale / incorrectly-ref'd Foyer items
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'FOYER'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'FOYER'")

    # 3. Re-seed items and variants
    op.execute(
        """
        DO $$
        DECLARE
            shoe_id    UUID;
            console_id UUID;
            mirror_id  UUID;
            wall_id    UUID;
            part_id    UUID;
            bench_id   UUID;
            key_id     UUID;
            light_id   UUID;
        BEGIN
            -- ── Insert room items ──────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Shoe Rack',              'Organized shoe storage near entrance.',                    'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Console Unit',           'Entry console for decor, keys and small storage.',         'table',       2, TRUE, now(), now()),
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Mirror Panel',           'Mirror feature to improve entry look and space feel.',     'mirror',      3, TRUE, now(), now()),
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Wall Paneling',          'Decorative wall finish for entry impact.',                 'layers',      4, TRUE, now(), now()),
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Partition',              'Soft separation between foyer and living/dining.',         'partition',   5, TRUE, now(), now()),
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Seating Bench',          'Small seating for footwear use.',                         'bench',       6, TRUE, now(), now()),
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Key Holder / Utility Shelf', 'Small utility organizer near entrance.',              'shelf',       7, TRUE, now(), now()),
                (gen_random_uuid(), 'FOYER', 'Foyer',
                 'Decorative Light',       'Entry mood lighting.',                                    'lightbulb',   8, TRUE, now(), now());

            -- Fetch IDs back
            SELECT id INTO shoe_id    FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Shoe Rack';
            SELECT id INTO console_id FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Console Unit';
            SELECT id INTO mirror_id  FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Mirror Panel';
            SELECT id INTO wall_id    FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Wall Paneling';
            SELECT id INTO part_id    FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Partition';
            SELECT id INTO bench_id   FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Seating Bench';
            SELECT id INTO key_id     FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Key Holder / Utility Shelf';
            SELECT id INTO light_id   FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Decorative Light';

            -- ── Shoe Rack variants (FIXED) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Basic shoe rack',         'Compact laminate shoe storage.',
                 'FIXED', NULL, NULL, 12000, 22000, 38000,  62000, 1, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Shoe rack with seat',     'Seating integrated with shoe storage.',
                 'FIXED', NULL, NULL, 22000, 38000, 58000,  92000, 2, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Tall shoe rack',          'Full-height vertical shoe storage.',
                 'FIXED', NULL, NULL, 18000, 32000, 52000,  85000, 3, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Shoe rack with mirror',   'Shoe storage with mirror panel.',
                 'FIXED', NULL, NULL, 24000, 42000, 68000, 105000, 4, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Ventilated shoe cabinet', 'Louvred / ventilated closed shoe cabinet.',
                 'FIXED', NULL, NULL, 20000, 36000, 60000,  98000, 5, TRUE, now(), now());

            -- ── Console Unit variants (FIXED) ─────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), console_id::TEXT, 'Console Unit',
                 'Basic console',                   'Simple entry console table.',
                 'FIXED', NULL, NULL, 14000, 24000,  38000,  62000, 1, TRUE, now(), now()),
                (gen_random_uuid(), console_id::TEXT, 'Console Unit',
                 'Console with drawer',             'Console with closed drawer storage.',
                 'FIXED', NULL, NULL, 18000, 30000,  48000,  78000, 2, TRUE, now(), now()),
                (gen_random_uuid(), console_id::TEXT, 'Console Unit',
                 'Floating console',                'Wall-mounted floating console.',
                 'FIXED', NULL, NULL, 16000, 28000,  45000,  72000, 3, TRUE, now(), now()),
                (gen_random_uuid(), console_id::TEXT, 'Console Unit',
                 'Designer console with wall panel','Console coordinated with feature wall panel.',
                 'FIXED', NULL, NULL, 35000, 55000,  85000, 135000, 4, TRUE, now(), now());

            -- ── Mirror Panel variants ─────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), mirror_id::TEXT, 'Mirror Panel',
                 'Plain mirror panel',   'Full-height plain mirror, default 4×6 ft.',
                 'AREA', 4, 6,  7680, 11520, 17280, 26400, 1, TRUE, now(), now()),
                (gen_random_uuid(), mirror_id::TEXT, 'Mirror Panel',
                 'Framed mirror',        'Mirror with decorative frame.',
                 'FIXED', NULL, NULL, 12000, 22000, 38000, 62000, 2, TRUE, now(), now()),
                (gen_random_uuid(), mirror_id::TEXT, 'Mirror Panel',
                 'Backlit mirror panel', 'Mirror with backlight for ambience.',
                 'FIXED', NULL, NULL, 22000, 38000, 58000, 92000, 3, TRUE, now(), now());

            -- ── Wall Paneling variants (AREA 8×7 default) ────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Laminate panel',            'Default 8×7 ft feature wall.',
                 'AREA', 8, 7,  34720,  49280,  71680, 109200, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Fluted panel',              'Fluted MDF / laminate feature.',
                 'AREA', 8, 7,  43680,  61600,  92400, 134400, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'MDF molding panel',         'Classic molding / wainscot style.',
                 'AREA', 8, 7,  40320,  57120,  85120, 126000, 3, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Veneer or PU panel',        'Natural veneer or PU painted feature.',
                 'AREA', 8, 7,  53200,  75600, 109200, 162400, 4, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Mirror + panel combination','Mirror inserts with laminate / fluted panel.',
                 'AREA', 8, 7,  49280,  70000, 103600, 154000, 5, TRUE, now(), now());

            -- ── Partition variants (FIXED) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), part_id::TEXT, 'Partition',
                 'Simple partition',       'Basic laminate / jaali divider.',
                 'FIXED', NULL, NULL, 18000,  32000,  52000,  85000, 1, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition',
                 'Display partition',      'Partition with display niches.',
                 'FIXED', NULL, NULL, 28000,  48000,  78000, 125000, 2, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition',
                 'Jaali partition',        'Decorative jaali / CNC screen.',
                 'FIXED', NULL, NULL, 22000,  40000,  65000, 105000, 3, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition',
                 'Glass partition',        'Clear / frosted glass divider.',
                 'FIXED', NULL, NULL, 32000,  55000,  88000, 140000, 4, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition',
                 'Metal + wood partition', 'MS / aluminium frame with wood infill.',
                 'FIXED', NULL, NULL, 35000,  60000,  95000, 155000, 5, TRUE, now(), now());

            -- ── Seating Bench variants (FIXED) ───────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bench_id::TEXT, 'Seating Bench',
                 'Basic bench',        'Simple entry bench.',
                 'FIXED', NULL, NULL,  6000, 12000, 20000, 35000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bench_id::TEXT, 'Seating Bench',
                 'Bench with storage', 'Lift-up or drawer storage under seat.',
                 'FIXED', NULL, NULL, 12000, 22000, 38000, 62000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bench_id::TEXT, 'Seating Bench',
                 'Cushioned bench',    'Comfort seat for entry.',
                 'FIXED', NULL, NULL, 10000, 18000, 32000, 55000, 3, TRUE, now(), now());

            -- ── Key Holder / Utility Shelf variants (FIXED) ──────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), key_id::TEXT, 'Key Holder / Utility Shelf',
                 'Wall key holder',   'Compact hooks / key rack.',
                 'FIXED', NULL, NULL, 2500,  5000,  9000, 16000, 1, TRUE, now(), now()),
                (gen_random_uuid(), key_id::TEXT, 'Key Holder / Utility Shelf',
                 'Shelf with hooks',  'Shelf plus hanging hooks.',
                 'FIXED', NULL, NULL, 4000,  8000, 14000, 24000, 2, TRUE, now(), now()),
                (gen_random_uuid(), key_id::TEXT, 'Key Holder / Utility Shelf',
                 'Drawer organizer',  'Mini drawer for keys and small items.',
                 'FIXED', NULL, NULL, 6000, 12000, 20000, 35000, 3, TRUE, now(), now());

            -- ── Decorative Light variants (FIXED) ────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), light_id::TEXT, 'Decorative Light',
                 'Wall light',           'Wall-mounted decorative fixture.',
                 'FIXED', NULL, NULL,  3500,  7000, 14000, 28000, 1, TRUE, now(), now()),
                (gen_random_uuid(), light_id::TEXT, 'Decorative Light',
                 'Pendant light',        'Pendant at entry / passage.',
                 'FIXED', NULL, NULL,  5000, 10000, 22000, 45000, 2, TRUE, now(), now()),
                (gen_random_uuid(), light_id::TEXT, 'Decorative Light',
                 'Backlit feature light','Backlit panel or cove feature.',
                 'FIXED', NULL, NULL, 12000, 24000, 42000, 72000, 3, TRUE, now(), now());
        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'FOYER'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'FOYER'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'FOYER'")
