"""Seed Kids Bedroom into catalog_rooms, room_items, and variants.

Revision ID: q1r2s3t4u5v6
Revises: p0q1r2s3t4u5
Create Date: 2026-05-17

Items (11 total):
  1. Wardrobe           (5 variants — AREA, 7×7 or 8×7)
  2. Single Bed         (4 variants — FIXED)
  3. Bunk Bed           (5 variants — FIXED)
  4. Study Table        (4 variants — FIXED)
  5. Bookshelf          (3 variants — FIXED)
  6. Toy Storage        (4 variants — FIXED)
  7. Wall Paneling      (4 variants — AREA 10×7)
  8. Wallpaper          (4 variants — AREA 10×8)
  9. False Ceiling      (3 variants — AREA 10×10)
 10. Cove / Night Light (3 variants — FIXED)
 11. Flooring           (3 variants — AREA 10×10)
"""

from alembic import op

revision = "q1r2s3t4u5v6"
down_revision = "p0q1r2s3t4u5"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom', 'Bedroom', 80, 200,
             'Kids storage, bed, study, toy storage, theme and safety design.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM'")

    op.execute(
        """
        DO $$
        DECLARE
            ward_id  UUID;
            sbed_id  UUID;
            bunk_id  UUID;
            stud_id  UUID;
            book_id  UUID;
            toy_id   UUID;
            wall_id  UUID;
            wpp_id   UUID;
            ceil_id  UUID;
            cove_id  UUID;
            floor_id UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Wardrobe',          'Kids wardrobe with safe and colourful options.',   'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Single Bed',        'Single bed options for child.',                    'bed',         2, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Bunk Bed',          'Two-level kids bed.',                              'bed',         3, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Study Table',       'Study area for child.',                            'desk',        4, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Bookshelf',         'Book storage and display.',                        'book',        5, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Toy Storage',       'Toy and activity storage.',                        'grid',        6, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Wall Paneling',     'Theme or safety wall panel.',                      'layers',      7, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Wallpaper',         'Theme wall covering.',                             'paint',       8, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'False Ceiling',     'Kids room ceiling design.',                        'layout',      9, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Cove / Night Light','Soft light for kids room.',                        'lightbulb',  10, TRUE, now(), now()),
                (gen_random_uuid(), 'KIDS_BEDROOM', 'Kids Bedroom',
                 'Flooring',          'Safe and easy flooring.',                          'square',     11, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO ward_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Wardrobe';
            SELECT id INTO sbed_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Single Bed';
            SELECT id INTO bunk_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Bunk Bed';
            SELECT id INTO stud_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Study Table';
            SELECT id INTO book_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Bookshelf';
            SELECT id INTO toy_id   FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Toy Storage';
            SELECT id INTO wall_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Wall Paneling';
            SELECT id INTO wpp_id   FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Wallpaper';
            SELECT id INTO ceil_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'False Ceiling';
            SELECT id INTO cove_id  FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Cove / Night Light';
            SELECT id INTO floor_id FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM' AND item_name = 'Flooring';

            -- ── Wardrobe (AREA) ───────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Hinged wardrobe',
                 '7 ft × 7 ft default. Hinged shutters, kid-safe corners.',
                 'AREA', 7, 7,  56350,  71050,  90650, 117600, 1, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Sliding wardrobe',
                 '7 ft × 7 ft sliding shutters for kids room.',
                 'AREA', 7, 7,  57820,  72520,  94080, 121520, 2, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with study',
                 'Wardrobe integrated with study ledge/desk.',
                 'AREA', 8, 7,  62720,  79520, 101920, 133280, 3, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with toy storage',
                 'Wardrobe with low toy compartments.',
                 'AREA', 8, 7,  61600,  78400, 100800, 131600, 4, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Theme wardrobe',
                 'Themed shutter graphics / colours.',
                 'AREA', 7, 7,  61250,  77420, 100450, 131320, 5, TRUE, now(), now());

            -- ── Single Bed (FIXED) ────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), sbed_id::TEXT, 'Single Bed',
                 'Single bed without storage', 'Simple single bed frame.',
                 'FIXED', NULL, NULL,  22000,  35000,  52000,  78000, 1, TRUE, now(), now()),
                (gen_random_uuid(), sbed_id::TEXT, 'Single Bed',
                 'Single bed with storage',    'Box / drawer storage single bed.',
                 'FIXED', NULL, NULL,  30000,  45000,  65000,  95000, 2, TRUE, now(), now()),
                (gen_random_uuid(), sbed_id::TEXT, 'Single Bed',
                 'Hydraulic single bed',       'Hydraulic lift single mattress storage.',
                 'FIXED', NULL, NULL,  35000,  52000,  72000, 105000, 3, TRUE, now(), now()),
                (gen_random_uuid(), sbed_id::TEXT, 'Single Bed',
                 'Theme bed',                  'Themed headboard / graphics.',
                 'FIXED', NULL, NULL,  38000,  58000,  82000, 120000, 4, TRUE, now(), now());

            -- ── Bunk Bed (FIXED) ──────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bunk_id::TEXT, 'Bunk Bed',
                 'Basic bunk bed',       'Standard twin bunk with ladder.',
                 'FIXED', NULL, NULL,  65000,  92000, 128000, 185000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bunk_id::TEXT, 'Bunk Bed',
                 'Bunk bed with storage','Bunk with stair / drawer storage.',
                 'FIXED', NULL, NULL,  78000, 110000, 152000, 218000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bunk_id::TEXT, 'Bunk Bed',
                 'Bunk bed with study',  'Lower study with upper bunk.',
                 'FIXED', NULL, NULL,  88000, 125000, 168000, 235000, 3, TRUE, now(), now()),
                (gen_random_uuid(), bunk_id::TEXT, 'Bunk Bed',
                 'Theme bunk bed',       'Themed bunk graphics / castle style.',
                 'FIXED', NULL, NULL,  95000, 135000, 182000, 255000, 4, TRUE, now(), now()),
                (gen_random_uuid(), bunk_id::TEXT, 'Bunk Bed',
                 'Bunk bed with slide',  'Play slide from bunk.',
                 'FIXED', NULL, NULL, 105000, 148000, 198000, 275000, 5, TRUE, now(), now());

            -- ── Study Table (FIXED) ───────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), stud_id::TEXT, 'Study Table',
                 'Basic study table',    'Simple study with drawer.',
                 'FIXED', NULL, NULL,  22000,  36000,  58000,  88000, 1, TRUE, now(), now()),
                (gen_random_uuid(), stud_id::TEXT, 'Study Table',
                 'Study with drawers',   'Pedestal drawer study.',
                 'FIXED', NULL, NULL,  28000,  45000,  68000, 102000, 2, TRUE, now(), now()),
                (gen_random_uuid(), stud_id::TEXT, 'Study Table',
                 'Study with bookshelf', 'Study + vertical bookshelf.',
                 'FIXED', NULL, NULL,  32000,  52000,  78000, 118000, 3, TRUE, now(), now()),
                (gen_random_uuid(), stud_id::TEXT, 'Study Table',
                 'Full study wall unit', 'Full wall study composition.',
                 'FIXED', NULL, NULL,  48000,  75000, 112000, 168000, 4, TRUE, now(), now());

            -- ── Bookshelf (FIXED) ─────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), book_id::TEXT, 'Bookshelf',
                 'Open bookshelf',         'Open shelf book storage.',
                 'FIXED', NULL, NULL,  14000,  24000,  40000,  68000, 1, TRUE, now(), now()),
                (gen_random_uuid(), book_id::TEXT, 'Bookshelf',
                 'Closed bookshelf',       'Shuttered bookcase.',
                 'FIXED', NULL, NULL,  20000,  34000,  55000,  92000, 2, TRUE, now(), now()),
                (gen_random_uuid(), book_id::TEXT, 'Bookshelf',
                 'Wall mounted bookshelf', 'Floating shelf book system.',
                 'FIXED', NULL, NULL,  16000,  28000,  46000,  78000, 3, TRUE, now(), now());

            -- ── Toy Storage (FIXED) ───────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), toy_id::TEXT, 'Toy Storage',
                 'Open toy storage',   'Open bins / shelves for toys.',
                 'FIXED', NULL, NULL,  12000,  22000,  38000,  62000, 1, TRUE, now(), now()),
                (gen_random_uuid(), toy_id::TEXT, 'Toy Storage',
                 'Closed toy storage', 'Shuttered toy cabinet.',
                 'FIXED', NULL, NULL,  18000,  32000,  52000,  85000, 2, TRUE, now(), now()),
                (gen_random_uuid(), toy_id::TEXT, 'Toy Storage',
                 'Toy storage bench',  'Bench seat with toy storage below.',
                 'FIXED', NULL, NULL,  16000,  28000,  46000,  75000, 3, TRUE, now(), now()),
                (gen_random_uuid(), toy_id::TEXT, 'Toy Storage',
                 'Theme storage unit', 'Themed toy cupboard.',
                 'FIXED', NULL, NULL,  22000,  38000,  62000, 102000, 4, TRUE, now(), now());

            -- ── Wall Paneling (AREA 10×7) ─────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Laminate panel',    '10×7 ft kids feature wall.',
                 'AREA', 10, 7,  43400,  61600,  89600, 133000, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Theme panel',       'Printed / themed panels.',
                 'AREA', 10, 7,  50400,  71400, 106400, 159600, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Fabric soft panel', 'Padded soft wall for safety.',
                 'AREA', 10, 7,  54600,  78400, 117600, 175000, 3, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Fluted panel',      'Fluted MDF feature.',
                 'AREA', 10, 7,  52500,  75600, 113400, 168000, 4, TRUE, now(), now());

            -- ── Wallpaper (AREA 10×8) ─────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper',
                 'Cartoon wallpaper',       '10×8 ft accent.',
                 'AREA', 10, 8,  6800, 11200, 18400, 30400, 1, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper',
                 'Pattern wallpaper',       'Geometric / soft pattern.',
                 'AREA', 10, 8,  6240, 10240, 16800, 28000, 2, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper',
                 'Educational wallpaper',   'Maps / learning graphics.',
                 'AREA', 10, 8,  7040, 11600, 19200, 32000, 3, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper',
                 'Custom theme wallpaper',  'Bespoke printed wall.',
                 'AREA', 10, 8,  8400, 14000, 23200, 38400, 4, TRUE, now(), now());

            -- ── False Ceiling (AREA 10×10) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Plain ceiling', '10×10 ft room.',
                 'AREA', 10, 10,  9800, 13500, 18500, 26500, 1, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Cove ceiling',  'Soft cove detail.',
                 'AREA', 10, 10, 12800, 17500, 24000, 34500, 2, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Theme ceiling', 'Cloud / star / theme ceiling treatment.',
                 'AREA', 10, 10, 15500, 21000, 29000, 41500, 3, TRUE, now(), now());

            -- ── Cove / Night Light (FIXED) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Night Light',
                 'Cove light',    'Bedroom cove LED.',
                 'FIXED', NULL, NULL,  6500, 12000, 22000, 38000, 1, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Night Light',
                 'Night light',   'Soft night lighting package.',
                 'FIXED', NULL, NULL,  3000,  6000, 12000, 22000, 2, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove / Night Light',
                 'Profile light', 'Profile linear accent.',
                 'FIXED', NULL, NULL,  9500, 18000, 32000, 55000, 3, TRUE, now(), now());

            -- ── Flooring (AREA 10×10) ─────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), floor_id::TEXT, 'Flooring',
                 'Vinyl flooring',     '10×10 ft kids room.',
                 'AREA', 10, 10,  8800, 13000, 19500, 29500, 1, TRUE, now(), now()),
                (gen_random_uuid(), floor_id::TEXT, 'Flooring',
                 'Wooden flooring',    'Engineered wood in kids room.',
                 'AREA', 10, 10, 15500, 23000, 34500, 52000, 2, TRUE, now(), now()),
                (gen_random_uuid(), floor_id::TEXT, 'Flooring',
                 'Soft mat flooring',  'Interlocking / soft play flooring.',
                 'AREA', 10, 10,  7200, 10800, 16500, 25000, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'KIDS_BEDROOM'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'KIDS_BEDROOM'")
