"""Seed Living Room into catalog_rooms, room_items, and variants.

Revision ID: n8o9p0q1r2s3
Revises: m7n8o9p0q1r2
Create Date: 2026-05-17

Items (11 total):
  1. TV Unit / Wall         (5 variants — FIXED)
  2. Crockery Unit          (4 variants — FIXED)
  3. Shoe Rack              (3 variants — FIXED)
  4. Partition / Display    (5 variants — FIXED)
  5. Wall Paneling          (6 variants — AREA 12×8 default)
  6. Console Unit           (3 variants — FIXED)
  7. Bookshelf / Display    (4 variants — FIXED)
  8. Seating Back Panel     (4 variants — AREA 10×4 default)
  9. False Ceiling          (5 variants — AREA 14×12 default)
 10. Cove / Profile Light   (3 variants — FIXED) [prices estimated]
 11. Wallpaper / Paint      (4 variants — AREA 14×10 default) [prices estimated]
"""

from alembic import op

revision = "n8o9p0q1r2s3"
down_revision = "m7n8o9p0q1r2"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'LIVING_ROOM', 'Living Room', 'Living', 150, 500,
             'TV wall, seating wall, crockery, partition and display elements.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM'")

    op.execute(
        """
        DO $$
        DECLARE
            tv_id     UUID;
            crock_id  UUID;
            shoe_id   UUID;
            part_id   UUID;
            wall_id   UUID;
            con_id    UUID;
            book_id   UUID;
            sbp_id    UUID;
            ceil_id   UUID;
            cove_id   UUID;
            wpp_id    UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'TV Unit / Wall',       'Main entertainment wall with panel and storage.',      'monitor',    1, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Crockery Unit',        'Display and storage for crockery and decor.',          'grid',       2, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Shoe Rack',            'Optional if foyer is not separate.',                   'layers',     3, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Partition / Display',  'Decorative partition or display unit.',                'columns',    4, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Wall Paneling',        'Feature wall treatment for living area.',              'grid',       5, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Console Unit',         'Decorative unit below mirror/artwork.',               'table',       6, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Bookshelf / Display',  'Open or closed display storage.',                     'book',        7, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Seating Back Panel',   'Designer panel behind sofa seating.',                 'layers',      8, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'False Ceiling',        'Ceiling design for living ambiance.',                 'layout',      9, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Cove / Profile Light', 'Mood and accent lighting.',                           'lightbulb',  10, TRUE, now(), now()),
                (gen_random_uuid(), 'LIVING_ROOM', 'Living Room',
                 'Wallpaper / Paint',    'Wall finish for living space.',                       'paint',      11, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO tv_id    FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'TV Unit / Wall';
            SELECT id INTO crock_id FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Crockery Unit';
            SELECT id INTO shoe_id  FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Shoe Rack';
            SELECT id INTO part_id  FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Partition / Display';
            SELECT id INTO wall_id  FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Wall Paneling';
            SELECT id INTO con_id   FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Console Unit';
            SELECT id INTO book_id  FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Bookshelf / Display';
            SELECT id INTO sbp_id   FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Seating Back Panel';
            SELECT id INTO ceil_id  FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'False Ceiling';
            SELECT id INTO cove_id  FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Cove / Profile Light';
            SELECT id INTO wpp_id   FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM' AND item_name = 'Wallpaper / Paint';

            -- ── TV Unit / Wall (FIXED) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit / Wall',
                 'Basic TV panel',           'Panel-led TV wall, laminate finish.',
                 'FIXED', NULL, NULL,  45000,  72000, 110000, 165000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit / Wall',
                 'TV panel with base unit',  'Panel with base cabinet and cable management.',
                 'FIXED', NULL, NULL,  58000,  92000, 140000, 210000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit / Wall',
                 'Full wall TV unit',        'Floor-to-ceiling TV wall composition.',
                 'FIXED', NULL, NULL,  85000, 135000, 205000, 310000, 3, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit / Wall',
                 'TV unit with storage',     'TV wall with generous closed storage.',
                 'FIXED', NULL, NULL,  72000, 115000, 175000, 265000, 4, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit / Wall',
                 'Premium designer TV wall', 'High-end bespoke TV feature wall.',
                 'FIXED', NULL, NULL, 110000, 175000, 265000, 395000, 5, TRUE, now(), now());

            -- ── Crockery Unit (FIXED) ─────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Basic crockery unit',   'Open + shutter crockery storage.',
                 'FIXED', NULL, NULL,  38000,  62000,  98000, 155000, 1, TRUE, now(), now()),
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Glass shutter crockery','Display-focused glass shutters.',
                 'FIXED', NULL, NULL,  48000,  78000, 122000, 195000, 2, TRUE, now(), now()),
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Tall crockery unit',    'Full-height crockery wall.',
                 'FIXED', NULL, NULL,  55000,  88000, 138000, 220000, 3, TRUE, now(), now()),
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Bar + crockery unit',   'Combined bar counter and crockery.',
                 'FIXED', NULL, NULL,  65000, 105000, 165000, 265000, 4, TRUE, now(), now());

            -- ── Shoe Rack (FIXED) ─────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Basic shoe rack',    'Compact living-zone shoe storage.',
                 'FIXED', NULL, NULL, 18000, 32000,  55000,  88000, 1, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Shoe rack with seat','Bench integrated shoe storage.',
                 'FIXED', NULL, NULL, 24000, 42000,  68000, 108000, 2, TRUE, now(), now()),
                (gen_random_uuid(), shoe_id::TEXT, 'Shoe Rack',
                 'Tall shoe rack',     'Vertical shoe cabinet in living zone.',
                 'FIXED', NULL, NULL, 20000, 36000,  58000,  95000, 3, TRUE, now(), now());

            -- ── Partition / Display (FIXED) ───────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), part_id::TEXT, 'Partition / Display',
                 'Open display partition',   'Open shelves / display partition.',
                 'FIXED', NULL, NULL,  32000,  55000,  88000, 145000, 1, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition / Display',
                 'Closed storage partition', 'Partition with closed storage.',
                 'FIXED', NULL, NULL,  42000,  72000, 115000, 185000, 2, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition / Display',
                 'Jaali partition',          'CNC / jaali decorative screen.',
                 'FIXED', NULL, NULL,  28000,  50000,  82000, 135000, 3, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition / Display',
                 'Glass partition',          'Glass divider between zones.',
                 'FIXED', NULL, NULL,  48000,  82000, 130000, 210000, 4, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Partition / Display',
                 'Metal frame display',      'Metal frame with wood / glass display.',
                 'FIXED', NULL, NULL,  52000,  88000, 140000, 225000, 5, TRUE, now(), now());

            -- ── Wall Paneling (AREA 12×8 default) ────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Laminate wall panel',    'Default 12×8 ft feature wall.',
                 'AREA', 12, 8,  65280,  91200, 132480, 196800, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Fluted panel',           'Fluted MDF / laminate wall.',
                 'AREA', 12, 8,  78720, 110400, 163200, 240000, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Veneer panel',           'Natural veneer feature wall.',
                 'AREA', 12, 8,  91200, 129600, 190080, 278400, 3, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'PU panel',               'PU painted MDF feature wall.',
                 'AREA', 12, 8,  84480, 120000, 177600, 264000, 4, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Marble laminate panel',  'Marble-look high-pressure laminate.',
                 'AREA', 12, 8,  72000, 103680, 151680, 225600, 5, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Fabric panel',           'Soft upholstered wall panel.',
                 'AREA', 12, 8,  88320, 126720, 187200, 278400, 6, TRUE, now(), now());

            -- ── Console Unit (FIXED) ──────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), con_id::TEXT, 'Console Unit',
                 'Basic console',      'Simple living console.',
                 'FIXED', NULL, NULL, 16000,  28000,  45000,  72000, 1, TRUE, now(), now()),
                (gen_random_uuid(), con_id::TEXT, 'Console Unit',
                 'Floating console',   'Wall-mounted console.',
                 'FIXED', NULL, NULL, 18000,  32000,  52000,  85000, 2, TRUE, now(), now()),
                (gen_random_uuid(), con_id::TEXT, 'Console Unit',
                 'Console with drawers','Console with drawer storage.',
                 'FIXED', NULL, NULL, 22000,  38000,  60000,  98000, 3, TRUE, now(), now());

            -- ── Bookshelf / Display (FIXED) ───────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), book_id::TEXT, 'Bookshelf / Display',
                 'Open shelf',                'Open display shelving.',
                 'FIXED', NULL, NULL,  22000,  38000,  62000, 102000, 1, TRUE, now(), now()),
                (gen_random_uuid(), book_id::TEXT, 'Bookshelf / Display',
                 'Closed bookshelf',          'Shuttered bookcase.',
                 'FIXED', NULL, NULL,  28000,  48000,  78000, 128000, 2, TRUE, now(), now()),
                (gen_random_uuid(), book_id::TEXT, 'Bookshelf / Display',
                 'Display cabinet with glass', 'Glass display cabinet.',
                 'FIXED', NULL, NULL,  35000,  58000,  92000, 152000, 3, TRUE, now(), now()),
                (gen_random_uuid(), book_id::TEXT, 'Bookshelf / Display',
                 'Full height library unit',  'Floor-to-ceiling library wall.',
                 'FIXED', NULL, NULL,  55000,  88000, 138000, 220000, 4, TRUE, now(), now());

            -- ── Seating Back Panel (AREA 10×4 default) ───────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), sbp_id::TEXT, 'Seating Back Panel',
                 'Laminate panel',       'Default 10×4 ft behind sofa.',
                 'AREA', 10, 4,  28800,  40800,  60800,  90000, 1, TRUE, now(), now()),
                (gen_random_uuid(), sbp_id::TEXT, 'Seating Back Panel',
                 'Fluted panel',         'Fluted feature behind seating.',
                 'AREA', 10, 4,  35200,  50000,  74000, 110000, 2, TRUE, now(), now()),
                (gen_random_uuid(), sbp_id::TEXT, 'Seating Back Panel',
                 'Fabric panel',         'Upholstered back panel.',
                 'AREA', 10, 4,  38000,  54000,  80000, 118000, 3, TRUE, now(), now()),
                (gen_random_uuid(), sbp_id::TEXT, 'Seating Back Panel',
                 'Mirror + panel design','Mirror inserts with panel field.',
                 'AREA', 10, 4,  36000,  51200,  76000, 112000, 4, TRUE, now(), now());

            -- ── False Ceiling (AREA 14×12 default) ───────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Plain ceiling',                   'Gypsum plain finish, default 14×12 ft.',
                 'AREA', 14, 12,  15960,  21840,  29400,  42000, 1, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Cove ceiling',                    'Peripheral cove detail.',
                 'AREA', 14, 12,  21000,  28560,  39480,  57120, 2, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Peripheral ceiling',              'Tray / peripheral drop.',
                 'AREA', 14, 12,  22680,  31080,  42840,  61320, 3, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Multi-level ceiling',             'Layered ceiling design.',
                 'AREA', 14, 12,  27720,  37800,  52080,  75600, 4, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Designer ceiling with profile light', 'High-end ceiling with profiles.',
                 'AREA', 14, 12,  32760,  44520,  60480,  87360, 5, TRUE, now(), now());

            -- ── Cove / Profile Light (FIXED) ──────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Profile Light',
                 'Cove strip light',      'LED strip in cove channel.',
                 'FIXED', NULL, NULL,  9000,  16000,  30000,  52000, 1, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Profile Light',
                 'Profile light',         'Profile linear accent lighting.',
                 'FIXED', NULL, NULL, 14000,  25000,  44000,  75000, 2, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Profile Light',
                 'Full cove + profile set','Complete cove and profile package.',
                 'FIXED', NULL, NULL, 20000,  35000,  60000, 105000, 3, TRUE, now(), now());

            -- ── Wallpaper / Paint (AREA 14×10 default) ───────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Premium paint',  '14×10 ft wall area.',
                 'AREA', 14, 10,  4200,  6440,  9800, 14700, 1, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Texture paint',  'Textured wall finish.',
                 'AREA', 14, 10,  7280, 10920, 16520, 24920, 2, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Wallpaper',      'Living room wallpaper.',
                 'AREA', 14, 10,  8960, 14560, 23800, 39200, 3, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Paint',
                 'Accent wall',    'Highlight wall treatment.',
                 'AREA', 14, 10,  4480,  6720, 10640, 16800, 4, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'LIVING_ROOM'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'LIVING_ROOM'")
