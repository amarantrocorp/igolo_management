"""Seed Parents Bedroom into catalog_rooms, room_items, and variants.

Revision ID: s3t4u5v6w7x8
Revises: r2s3t4u5v6w7
Create Date: 2026-05-17

Items (9 total):
  1. Hinged Wardrobe       (4 variants — AREA, 8×7 / 8×8 / 9×7)
  2. Queen Bed             (4 variants — FIXED)
  3. Side Table            (3 variants — FIXED)
  4. Dresser               (3 variants — FIXED)
  5. TV Unit               (3 variants — FIXED)
  6. Comfortable Seating   (3 variants — FIXED)
  7. Wall Panel            (3 variants — AREA, 8×7 / 10×8)
  8. False Ceiling         (3 variants — AREA 10×10)
  9. Painting / Wallpaper  (3 variants — AREA, 12×10 / 10×8)
"""

from alembic import op

revision = "s3t4u5v6w7x8"
down_revision = "r2s3t4u5v6w7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom', 'Bedroom', 100, 250,
             'Comfortable, safe and easy-access furniture for parents.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM'")

    op.execute(
        """
        DO $$
        DECLARE
            ward_id  UUID;
            bed_id   UUID;
            side_id  UUID;
            dres_id  UUID;
            tv_id    UUID;
            seat_id  UUID;
            wall_id  UUID;
            ceil_id  UUID;
            wpp_id   UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'Hinged Wardrobe',      'Easy access storage preferred for parents.',       'grid',       1, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'Queen Bed',            'Comfortable bed with proper height.',               'bed',        2, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'Side Table',           'Simple bedside storage.',                           'table',      3, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'Dresser',              'Mirror and storage.',                               'mirror',     4, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'TV Unit',              'Simple TV panel/storage.',                          'monitor',    5, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'Comfortable Seating',  'Small seating or reading chair area.',              'armchair',   6, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'Wall Panel',           'Simple soft bedroom wall design.',                  'layers',     7, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'False Ceiling',        'Simple ceiling treatment.',                         'layout',     8, TRUE, now(), now()),
                (gen_random_uuid(), 'PARENTS_BEDROOM', 'Parents Bedroom',
                 'Painting / Wallpaper', 'Easy-maintenance wall finish.',                     'paint',      9, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO ward_id FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'Hinged Wardrobe';
            SELECT id INTO bed_id  FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'Queen Bed';
            SELECT id INTO side_id FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'Side Table';
            SELECT id INTO dres_id FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'Dresser';
            SELECT id INTO tv_id   FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'TV Unit';
            SELECT id INTO seat_id FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'Comfortable Seating';
            SELECT id INTO wall_id FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'Wall Panel';
            SELECT id INTO ceil_id FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'False Ceiling';
            SELECT id INTO wpp_id  FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM' AND item_name = 'Painting / Wallpaper';

            -- ── Hinged Wardrobe (AREA) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ward_id::TEXT, 'Hinged Wardrobe',
                 'Hinged wardrobe',                   '8 ft × 7 ft. Hinged shutters, easy reach.',
                 'AREA', 8, 7,  64400,  81200, 103600, 134400, 1, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Hinged Wardrobe',
                 'Hinged wardrobe with loft',          'Hinged run with overhead loft.',
                 'AREA', 8, 8,  71680,  90880, 116480, 152320, 2, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Hinged Wardrobe',
                 'Hinged wardrobe with mirror',        'Mirror shutter hinged wardrobe.',
                 'AREA', 8, 7,  68320,  85120, 110880, 144480, 3, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Hinged Wardrobe',
                 'Hinged wardrobe with drawer section','Built-in drawer stack in hinged run.',
                 'AREA', 9, 7,  74340,  93240, 120960, 157500, 4, TRUE, now(), now());

            -- ── Queen Bed (FIXED) ─────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bed_id::TEXT, 'Queen Bed',
                 'Queen bed without storage', 'Accessible height queen frame.',
                 'FIXED', NULL, NULL,  34000,  50000,  72000, 105000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Queen Bed',
                 'Queen bed with storage',    'Queen with box / drawer storage.',
                 'FIXED', NULL, NULL,  42000,  58000,  82000, 120000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Queen Bed',
                 'Hydraulic queen bed',       'Easy-lift hydraulic storage.',
                 'FIXED', NULL, NULL,  48000,  68000,  95000, 138000, 3, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Queen Bed',
                 'Low-height comfort bed',    'Lower bed height for easy access.',
                 'FIXED', NULL, NULL,  38000,  55000,  78000, 115000, 4, TRUE, now(), now());

            -- ── Side Table (FIXED) ────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Basic side table',      'Simple parents bedside.',
                 'FIXED', NULL, NULL,  7000, 12000, 19000, 30000, 1, TRUE, now(), now()),
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Two drawer side table', 'Twin-drawer easy-access bedside.',
                 'FIXED', NULL, NULL,  9000, 15000, 23000, 36000, 2, TRUE, now(), now()),
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Floating side table',   'Wall-mounted bedside for clear floor.',
                 'FIXED', NULL, NULL,  8500, 14000, 22000, 35000, 3, TRUE, now(), now());

            -- ── Dresser (FIXED) ───────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), dres_id::TEXT, 'Dresser',
                 'Dresser with mirror',   'Dressing mirror + drawers.',
                 'FIXED', NULL, NULL,  26000,  42000,  68000, 105000, 1, TRUE, now(), now()),
                (gen_random_uuid(), dres_id::TEXT, 'Dresser',
                 'Dresser with storage',  'Extra drawer storage dresser.',
                 'FIXED', NULL, NULL,  28000,  46000,  72000, 112000, 2, TRUE, now(), now()),
                (gen_random_uuid(), dres_id::TEXT, 'Dresser',
                 'Backlit mirror dresser','Dresser with backlit mirror.',
                 'FIXED', NULL, NULL,  32000,  52000,  82000, 128000, 3, TRUE, now(), now());

            -- ── TV Unit (FIXED) ───────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'Basic TV panel',         'Compact parents room TV.',
                 'FIXED', NULL, NULL,  26000,  42000,  65000, 100000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'TV panel with base unit','TV with base cabinet.',
                 'FIXED', NULL, NULL,  32000,  52000,  78000, 118000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'TV unit with storage',   'TV wall with side storage.',
                 'FIXED', NULL, NULL,  38000,  60000,  90000, 138000, 3, TRUE, now(), now());

            -- ── Comfortable Seating (FIXED) ───────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), seat_id::TEXT, 'Comfortable Seating',
                 'Single chair',    'Comfortable reading / accent chair.',
                 'FIXED', NULL, NULL,  10000, 18000, 32000,  55000, 1, TRUE, now(), now()),
                (gen_random_uuid(), seat_id::TEXT, 'Comfortable Seating',
                 'Bench seating',   'Bed end or wall bench.',
                 'FIXED', NULL, NULL,  14000, 24000, 40000,  68000, 2, TRUE, now(), now()),
                (gen_random_uuid(), seat_id::TEXT, 'Comfortable Seating',
                 'Storage bench',   'Bench with lift-up storage.',
                 'FIXED', NULL, NULL,  18000, 30000, 48000,  78000, 3, TRUE, now(), now());

            -- ── Wall Panel (AREA — mixed dims) ────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wall Panel',
                 'Laminate panel',  '8×7 ft parents feature wall.',
                 'AREA',  8, 7,  34720,  49280,  71680, 106400, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Panel',
                 'Fabric panel',    'Soft upholstered panel.',
                 'AREA',  8, 7,  43680,  62720,  94080, 140000, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Panel',
                 'Wallpaper wall',  'Wallpaper feature for parents room.',
                 'AREA', 10, 8,   6240,  10240,  16800,  28000, 3, TRUE, now(), now());

            -- ── False Ceiling (AREA 10×10) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Plain ceiling',      '10×10 ft parents room.',
                 'AREA', 10, 10,  10000, 13800, 18800, 27000, 1, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Cove ceiling',       'Soft cove ceiling.',
                 'AREA', 10, 10,  13000, 17800, 24500, 35000, 2, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Peripheral ceiling', 'Tray peripheral ceiling.',
                 'AREA', 10, 10,  14000, 19200, 26200, 37500, 3, TRUE, now(), now());

            -- ── Painting / Wallpaper (AREA — mixed dims) ─────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wpp_id::TEXT, 'Painting / Wallpaper',
                 'Premium paint',  '12×10 ft wall area.',
                 'AREA', 12, 10,  3360,  5040,  7680, 11760, 1, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Painting / Wallpaper',
                 'Texture paint',  'Low-sheen texture option.',
                 'AREA', 12, 10,  5760,  8640, 13200, 20160, 2, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Painting / Wallpaper',
                 'Wallpaper',      'Accent wallpaper.',
                 'AREA', 10,  8,  6560, 10800, 17600, 29200, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'PARENTS_BEDROOM'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'PARENTS_BEDROOM'")
