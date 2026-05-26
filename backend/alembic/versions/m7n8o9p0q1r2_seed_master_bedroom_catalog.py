"""Seed Master Bedroom into catalog_rooms, room_items, and variants.

Revision ID: m7n8o9p0q1r2
Revises: l6m7n8o9p0q1
Create Date: 2026-05-17

Items:
  1. Wardrobe           (7 variants — AREA 9×7 default, except Walk-in FIXED)
  2. Bed                (6 variants — FIXED)
  3. Side Table         (4 variants — FIXED)
  4. Dresser            (4 variants — FIXED)
  5. TV Unit            (4 variants — FIXED)
  6. Study Table        (4 variants — FIXED)
  7. Bed Back Panel     (5 variants — AREA 10×7 default)
  8. Wall Paneling      (5 variants — AREA 10×7 default)
  9. False Ceiling      (4 variants — AREA 12×12 default)
 10. Cove Light         (3 variants — FIXED)
 11. Wallpaper/Painting (4 variants — AREA, see per-variant dims)
 12. Flooring           (3 variants — AREA 12×12 default)
"""

from alembic import op

revision = "m7n8o9p0q1r2"
down_revision = "l6m7n8o9p0q1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Ensure Master Bedroom exists in catalog_rooms
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom', 'Bedroom', 100, 300,
             'Main bedroom with wardrobe, bed, dresser, TV, study and wall finishes.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    # 2. Clear any stale data
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM'")

    # 3. Seed items and variants
    op.execute(
        """
        DO $$
        DECLARE
            ward_id    UUID;
            bed_id     UUID;
            side_id    UUID;
            dress_id   UUID;
            tv_id      UUID;
            study_id   UUID;
            bbp_id     UUID;
            wall_id    UUID;
            ceil_id    UUID;
            cove_id    UUID;
            wpp_id     UUID;
            floor_id   UUID;
        BEGIN
            -- ── Insert room items ──────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Wardrobe',           'Main bedroom storage.',                         'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Bed',                'Main bed setup with or without storage.',        'bed',         2, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Side Table',         'Bedside drawer or floating unit.',               'table',       3, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Dresser',            'Mirror and dressing storage.',                   'mirror',      4, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'TV Unit',            'Bedroom TV wall or base unit.',                  'monitor',     5, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Study Table',        'Work surface with drawers or overhead storage.', 'desk',        6, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Bed Back Panel',     'Designer wall behind bed.',                      'layers',      7, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Wall Paneling',      'Extra decorative panels.',                       'grid',        8, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'False Ceiling',      'Bedroom ceiling design.',                        'layout',      9, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Cove Light',         'Soft bedroom lighting.',                         'lightbulb',  10, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Wallpaper / Painting','Bedroom wall finish.',                          'paint',      11, TRUE, now(), now()),
                (gen_random_uuid(), 'MASTER_BEDROOM', 'Master Bedroom',
                 'Flooring',           'Bedroom floor finish.',                          'square',     12, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO ward_id  FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Wardrobe';
            SELECT id INTO bed_id   FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Bed';
            SELECT id INTO side_id  FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Side Table';
            SELECT id INTO dress_id FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Dresser';
            SELECT id INTO tv_id    FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'TV Unit';
            SELECT id INTO study_id FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Study Table';
            SELECT id INTO bbp_id   FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Bed Back Panel';
            SELECT id INTO wall_id  FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Wall Paneling';
            SELECT id INTO ceil_id  FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'False Ceiling';
            SELECT id INTO cove_id  FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Cove Light';
            SELECT id INTO wpp_id   FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Wallpaper / Painting';
            SELECT id INTO floor_id FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM' AND item_name = 'Flooring';

            -- ── Wardrobe variants ─────────────────────────────────────────────
            -- AREA items use the default dims shown; Walk-in is FIXED (lump sum)
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Sliding Wardrobe',
                 '9 ft × 7 ft default. Sliding shutters, internal layout.',
                 'AREA', 9, 7,  78750,  97650, 126000, 166950, 1, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Hinged Wardrobe',
                 '8 ft × 7 ft default. Swing shutters, full visibility.',
                 'AREA', 8, 7,  64400,  81200, 103600, 134400, 2, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Walk-in Wardrobe',
                 'Lump sum base with island, glass shutters, accessories.',
                 'FIXED', NULL, NULL, 175000, 275000, 425000, 650000, 3, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with loft',
                 '9 ft × 8 ft with overhead loft storage.',
                 'AREA', 9, 8,  84960, 106560, 138240, 183600, 4, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with mirror',
                 '9 ft × 7 ft with mirror shutter section.',
                 'AREA', 9, 7,  80640,  99540, 129150, 171360, 5, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with dresser',
                 'Integrated dresser section in run. 10 ft × 7 ft default.',
                 'AREA', 10, 7,  85400, 106400, 138600, 183400, 6, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with study attached',
                 'Wardrobe run with attached study desk. 11 ft × 7 ft default.',
                 'AREA', 11, 7,  88550, 111650, 144760, 190960, 7, TRUE, now(), now());

            -- ── Bed variants (FIXED) ──────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bed_id::TEXT, 'Bed',
                 'King bed without storage',
                 'King platform / simple frame.',
                 'FIXED', NULL, NULL,  38000,  55000,  78000, 115000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Bed',
                 'King bed with storage',
                 'King size with hydraulic / box storage.',
                 'FIXED', NULL, NULL,  52000,  70000,  98000, 145000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Bed',
                 'Queen bed without storage',
                 'Queen platform bed.',
                 'FIXED', NULL, NULL,  32000,  48000,  68000,  98000, 3, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Bed',
                 'Queen bed with storage',
                 'Queen size with hydraulic / box storage.',
                 'FIXED', NULL, NULL,  42000,  58000,  82000, 120000, 4, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Bed',
                 'Hydraulic storage bed',
                 'Hydraulic lift storage (king/queen scale).',
                 'FIXED', NULL, NULL,  48000,  68000,  95000, 138000, 5, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Bed',
                 'Designer bed with back panel',
                 'Bed with coordinated designer back panel.',
                 'FIXED', NULL, NULL,  72000, 105000, 152000, 225000, 6, TRUE, now(), now());

            -- ── Side Table variants (FIXED) ───────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Single drawer side table', 'One-drawer bedside.',
                 'FIXED', NULL, NULL,  7500, 12500, 19000,  30000, 1, TRUE, now(), now()),
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Two drawer side table',    'Twin-drawer bedside.',
                 'FIXED', NULL, NULL,  9000, 15000, 23000,  36000, 2, TRUE, now(), now()),
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Floating side table',      'Wall-mounted bedside.',
                 'FIXED', NULL, NULL,  8500, 14000, 22000,  35000, 3, TRUE, now(), now()),
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Side table with light',    'Bedside with integrated light.',
                 'FIXED', NULL, NULL, 12000, 20000, 32000,  52000, 4, TRUE, now(), now());

            -- ── Dresser variants (FIXED) ──────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), dress_id::TEXT, 'Dresser',
                 'Dresser with mirror',   'Dresser + mirror combo.',
                 'FIXED', NULL, NULL,  26000,  42000,  68000, 105000, 1, TRUE, now(), now()),
                (gen_random_uuid(), dress_id::TEXT, 'Dresser',
                 'Dresser with storage',  'Extra drawer storage dresser.',
                 'FIXED', NULL, NULL,  30000,  48000,  75000, 118000, 2, TRUE, now(), now()),
                (gen_random_uuid(), dress_id::TEXT, 'Dresser',
                 'Floating dresser',      'Wall-mounted dresser unit.',
                 'FIXED', NULL, NULL,  28000,  45000,  72000, 112000, 3, TRUE, now(), now()),
                (gen_random_uuid(), dress_id::TEXT, 'Dresser',
                 'Backlit mirror dresser','Dresser with backlit mirror.',
                 'FIXED', NULL, NULL,  35000,  55000,  88000, 138000, 4, TRUE, now(), now());

            -- ── TV Unit variants (FIXED) ──────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'Basic TV panel',        'Compact bedroom TV panel.',
                 'FIXED', NULL, NULL,  28000,  45000,  68000, 105000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'TV panel with base unit','Panel with base storage.',
                 'FIXED', NULL, NULL,  36000,  58000,  88000, 135000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'Full wall TV unit',     'Full-height bedroom TV wall.',
                 'FIXED', NULL, NULL,  52000,  82000, 125000, 195000, 3, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'TV unit with storage',  'TV wall with generous storage.',
                 'FIXED', NULL, NULL,  44000,  70000, 108000, 168000, 4, TRUE, now(), now());

            -- ── Study Table variants (FIXED) ──────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), study_id::TEXT, 'Study Table',
                 'Basic study table',          'Simple study top.',
                 'FIXED', NULL, NULL,  22000,  36000,  58000,  88000, 1, TRUE, now(), now()),
                (gen_random_uuid(), study_id::TEXT, 'Study Table',
                 'Study with drawers',         'Study with drawer pedestal.',
                 'FIXED', NULL, NULL,  28000,  45000,  70000, 105000, 2, TRUE, now(), now()),
                (gen_random_uuid(), study_id::TEXT, 'Study Table',
                 'Study with overhead storage','Overhead cabinets above study.',
                 'FIXED', NULL, NULL,  32000,  52000,  78000, 118000, 3, TRUE, now(), now()),
                (gen_random_uuid(), study_id::TEXT, 'Study Table',
                 'Wall mounted study unit',    'Floating / wall-mounted study.',
                 'FIXED', NULL, NULL,  26000,  42000,  65000,  98000, 4, TRUE, now(), now());

            -- ── Bed Back Panel variants (AREA 10×7 default) ───────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bbp_id::TEXT, 'Bed Back Panel',
                 'Laminate back panel',  '10 ft × 7 ft default. Laminate / groove bed back.',
                 'AREA', 10, 7,  50400,  71400, 106400, 157500, 1, TRUE, now(), now()),
                (gen_random_uuid(), bbp_id::TEXT, 'Bed Back Panel',
                 'Fluted back panel',    'Fluted feature behind bed.',
                 'AREA', 10, 7,  61600,  87500, 129500, 192500, 2, TRUE, now(), now()),
                (gen_random_uuid(), bbp_id::TEXT, 'Bed Back Panel',
                 'Fabric back panel',    'Upholstered bed back.',
                 'AREA', 10, 7,  66500,  94500, 140000, 206500, 3, TRUE, now(), now()),
                (gen_random_uuid(), bbp_id::TEXT, 'Bed Back Panel',
                 'PU/veneer back panel', 'PU paint or veneer feature.',
                 'AREA', 10, 7,  63000,  89600, 133000, 197400, 4, TRUE, now(), now()),
                (gen_random_uuid(), bbp_id::TEXT, 'Bed Back Panel',
                 'Backlit panel',        'Backlit bed feature wall.',
                 'AREA', 10, 7,  68600,  98000, 145600, 217000, 5, TRUE, now(), now());

            -- ── Wall Paneling variants (AREA 10×7 default) ───────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Laminate panel',   '10×7 ft accent wall.',
                 'AREA', 10, 7,  47600,  67200,  99400, 147000, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Fluted panel',     'Fluted MDF feature.',
                 'AREA', 10, 7,  57400,  82600, 122500, 180600, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'MDF molding',      'Molding / wainscot style.',
                 'AREA', 10, 7,  53200,  77000, 113400, 168000, 3, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Veneer panel',     'Natural veneer wall.',
                 'AREA', 10, 7,  64400,  92400, 136500, 203000, 4, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Paneling',
                 'Fabric panel',     'Soft upholstered panel.',
                 'AREA', 10, 7,  63000,  90300, 134400, 199500, 5, TRUE, now(), now());

            -- ── False Ceiling variants (AREA 12×12 default) ───────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Plain ceiling',              '12×12 ft bedroom.',
                 'AREA', 12, 12,  14400,  19872,  27072,  38880, 1, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Cove ceiling',               'Peripheral cove.',
                 'AREA', 12, 12,  18720,  25632,  35280,  50400, 2, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Peripheral ceiling',         'Tray ceiling detail.',
                 'AREA', 12, 12,  20160,  27648,  37728,  54000, 3, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Ceiling with curtain groove', 'Ceiling with curtain pocket.',
                 'AREA', 12, 12,  21600,  29520,  40320,  57600, 4, TRUE, now(), now());

            -- ── Cove Light variants (FIXED) ───────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), cove_id::TEXT, 'Cove Light',
                 'Cove strip light',    'LED strip in bedroom cove.',
                 'FIXED', NULL, NULL,  7500, 14000, 26000,  45000, 1, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove Light',
                 'Profile light',       'Profile linear in bedroom.',
                 'FIXED', NULL, NULL, 11000, 20000, 35000,  60000, 2, TRUE, now(), now()),
                (gen_random_uuid(), cove_id::TEXT, 'Cove Light',
                 'Reading light setup', 'Bed reading lights package.',
                 'FIXED', NULL, NULL,  6000, 12000, 22000,  40000, 3, TRUE, now(), now());

            -- ── Wallpaper / Painting variants (AREA, per-variant dims) ─────────
            -- Premium paint & Texture paint: 12×10 ft wall
            -- Wallpaper & Accent wall: 10×8 ft wall
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Painting',
                 'Premium paint',  '12×10 ft wall area.',
                 'AREA', 12, 10,  3600,  5520,  8400, 12600, 1, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Painting',
                 'Texture paint',  'Textured finish.',
                 'AREA', 12, 10,  6240,  9360, 14160, 21360, 2, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Painting',
                 'Wallpaper',      'Bedroom wallpaper.',
                 'AREA', 10,  8,  7360, 11840, 19600, 32800, 3, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Wallpaper / Painting',
                 'Accent wall',    'Highlight wall treatment.',
                 'AREA', 10,  8,  3200,  4960,  7600, 12000, 4, TRUE, now(), now());

            -- ── Flooring variants (AREA 12×12 default) ───────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), floor_id::TEXT, 'Flooring',
                 'Vinyl flooring',           '12×12 ft bedroom floor.',
                 'AREA', 12, 12,  13680,  20160,  30240,  46080, 1, TRUE, now(), now()),
                (gen_random_uuid(), floor_id::TEXT, 'Flooring',
                 'Wooden flooring',          'Engineered / solid wood.',
                 'AREA', 12, 12,  23760,  35280,  52560,  79200, 2, TRUE, now(), now()),
                (gen_random_uuid(), floor_id::TEXT, 'Flooring',
                 'Laminate wooden flooring', 'Laminate wood-look flooring.',
                 'AREA', 12, 12,  18000,  26640,  39600,  59040, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'MASTER_BEDROOM'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'MASTER_BEDROOM'")
