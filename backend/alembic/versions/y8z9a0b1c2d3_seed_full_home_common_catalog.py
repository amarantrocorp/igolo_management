"""Seed Full Home Common Works into catalog_rooms, room_items, and variants.

Revision ID: y8z9a0b1c2d3
Revises: x7y8z9a0b1c2
Create Date: 2026-05-17

Items (11 total):
  1.  False Ceiling             (5 — AREA)
  2.  Painting                  (1 — AREA 20×20)
  3.  Wallpaper                 (1 — AREA 10×5)
  4.  Flooring                  (1 — AREA 10×10)
  5.  Electrical Points         (1 — FIXED qty)
  6.  Lighting Supply           (3 — FIXED)
  7.  Glass Work (full home)    (2 — AREA mixed)
  8.  Curtains & Blinds         (3 — AREA running ft)
  9.  Deep Cleaning             (2 — AREA 40×30)
 10.  Civil Minor Works         (2 — FIXED)
 11.  Plumbing Minor Works      (2 — FIXED)
"""

from alembic import op

revision = "y8z9a0b1c2d3"
down_revision = "x7y8z9a0b1c2"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Common', 0, 9999,
             'Shared works across rooms — ceiling, painting, lighting, flooring and civil work.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON'")

    op.execute(
        """
        DO $$
        DECLARE
            ceil_id  UUID;
            pain_id  UUID;
            wall_id  UUID;
            flor_id  UUID;
            elec_id  UUID;
            lght_id  UUID;
            glas_id  UUID;
            curt_id  UUID;
            cln_id   UUID;
            civil_id UUID;
            plmb_id  UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'False Ceiling',            'Gypsum plain, cove, multi-level, and designer ceilings.',        'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Painting',                 'Putty + primer + finish paint.',                                 'grid',        2, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Wallpaper',                'Accent / full-wall wallpaper.',                                  'layers',      3, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Flooring',                 'Vitrified / wooden / SPC / marble.',                             'grid',        4, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Electrical Points',        'Light / fan / switchboard add-ons.',                             'lightbulb',   5, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Lighting Supply (fixtures)','Indicative fixture packages by home size band.',               'lightbulb',   6, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Glass Work (full home)',   'Partitions, railings, and shower glass allowance.',              'columns',     7, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Curtains & Blinds',        'Window treatments by running width.',                            'grid',        8, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Deep Cleaning',            'Post-interior deep clean by carpet area.',                       'grid',        9, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Civil Minor Works',        'Small chipping, patching, and making-good.',                     'grid',       10, TRUE, now(), now()),
                (gen_random_uuid(), 'FULL_HOME_COMMON', 'Full Home Common Works', 'Plumbing Minor Works',     'Extra points, drain changes, and small fixes.',                  'grid',       11, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO ceil_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'False Ceiling';
            SELECT id INTO pain_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Painting';
            SELECT id INTO wall_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Wallpaper';
            SELECT id INTO flor_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Flooring';
            SELECT id INTO elec_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Electrical Points';
            SELECT id INTO lght_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Lighting Supply (fixtures)';
            SELECT id INTO glas_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Glass Work (full home)';
            SELECT id INTO curt_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Curtains & Blinds';
            SELECT id INTO cln_id   FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Deep Cleaning';
            SELECT id INTO civil_id FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Civil Minor Works';
            SELECT id INTO plmb_id  FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON' AND item_name = 'Plumbing Minor Works';

            -- ── False Ceiling (AREA) ──────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Plain gypsum ceiling',     'Flat gypsum board ceiling by area.',
                 'AREA', 10, 10,  12000,  16000,  22000,  32000, 1, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Cove ceiling',             'Peripheral cove with profile slot.',
                 'AREA', 10, 10,  16000,  21000,  28000,  40000, 2, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Multi-level ceiling',      'Dropped levels and bulkheads.',
                 'AREA', 10, 10,  20000,  27000,  36000,  52000, 3, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Peripheral ceiling only',  'Ceiling band around room edge.',
                 'AREA', 12,  3,   6480,   8640,  11520,  16560, 4, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Designer profile ceiling', 'Custom profiles and coffered detail.',
                 'AREA', 10, 10,  26000,  35000,  48000,  72000, 5, TRUE, now(), now());

            -- ── Painting (AREA — 20×20 ft default) ───────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), pain_id::TEXT, 'Painting',
                 'Wall painting', 'Wall area defaults to 400 sq.ft.',
                 'AREA', 20, 20,  11200,  16000,  24000,  36000, 1, TRUE, now(), now());

            -- ── Wallpaper (AREA — 10×5 ft default) ───────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wallpaper',
                 'Accent / full-wall wallpaper', 'Default 50 sq.ft accent wall.',
                 'AREA', 10, 5,   4500,   7500,  12500,  22500, 1, TRUE, now(), now());

            -- ── Flooring (AREA — 10×10 ft default) ───────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), flor_id::TEXT, 'Flooring',
                 'Flooring', 'Default 100 sq.ft. Premium variants available.',
                 'AREA', 10, 10,  12000,  18000,  30000,  55000, 1, TRUE, now(), now());

            -- ── Electrical Points (FIXED — qty-based) ─────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), elec_id::TEXT, 'Electrical Points',
                 'Electrical points', 'Per-piece additions for points and lights.',
                 'FIXED', NULL, NULL,  0,  0,  0,  0, 1, TRUE, now(), now());

            -- ── Lighting Supply (FIXED) ───────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), lght_id::TEXT, 'Lighting Supply (fixtures)',
                 '2 BHK lighting pack',  'Basic whole-home fixture allowance.',
                 'FIXED', NULL, NULL,   45000,   72000,  105000,  165000, 1, TRUE, now(), now()),
                (gen_random_uuid(), lght_id::TEXT, 'Lighting Supply (fixtures)',
                 '3 BHK lighting pack',  'Mid-size home fixture allowance.',
                 'FIXED', NULL, NULL,   62000,   98000,  145000,  225000, 2, TRUE, now(), now()),
                (gen_random_uuid(), lght_id::TEXT, 'Lighting Supply (fixtures)',
                 '4 BHK+ lighting pack', 'Large home fixture allowance.',
                 'FIXED', NULL, NULL,   85000,  135000,  198000,  310000, 3, TRUE, now(), now());

            -- ── Glass Work (AREA mixed) ───────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), glas_id::TEXT, 'Glass Work (full home)',
                 'Internal glass partitions',      'Default 40 sq.ft toughened partitions.',
                 'AREA',  8, 5,  16800,  24800,  36800,   55200, 1, TRUE, now(), now()),
                (gen_random_uuid(), glas_id::TEXT, 'Glass Work (full home)',
                 'Stair / balcony railing glass',  '16 ft typical combined run.',
                 'AREA', 16, 1,  41600,  62400,  92800,  140800, 2, TRUE, now(), now());

            -- ── Curtains & Blinds (AREA — running ft × 1) ────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), curt_id::TEXT, 'Curtains & Blinds',
                 'Basic curtains',           '24 ft total window width default.',
                 'AREA', 24, 1,  19200,  33600,  52800,  84000, 1, TRUE, now(), now()),
                (gen_random_uuid(), curt_id::TEXT, 'Curtains & Blinds',
                 'Roller / zebra blinds',    '20 ft width default.',
                 'AREA', 20, 1,  13000,  22000,  35000,  56000, 2, TRUE, now(), now()),
                (gen_random_uuid(), curt_id::TEXT, 'Curtains & Blinds',
                 'Wooden / Venetian blinds', '16 ft width default.',
                 'AREA', 16, 1,  19200,  30400,  46400,  72000, 3, TRUE, now(), now());

            -- ── Deep Cleaning (AREA — 40×30 ft) ──────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), cln_id::TEXT, 'Deep Cleaning',
                 'Basic deep clean',      'Default 1200 sq.ft carpet area.',
                 'AREA', 40, 30,  14400,  21600,  31200,  45600, 1, TRUE, now(), now()),
                (gen_random_uuid(), cln_id::TEXT, 'Deep Cleaning',
                 'Move-in ready clean',   'Default 1200 sq.ft with detail pass.',
                 'AREA', 40, 30,  21600,  31200,  45600,  66000, 2, TRUE, now(), now());

            -- ── Civil Minor Works (FIXED) ─────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), civil_id::TEXT, 'Civil Minor Works',
                 'Minor patching pack', 'Up to ~50 sq.ft equivalent touch-up.',
                 'FIXED', NULL, NULL,   8500,  14000,  22000,  35000, 1, TRUE, now(), now()),
                (gen_random_uuid(), civil_id::TEXT, 'Civil Minor Works',
                 'Niche / box cutting',  'TV / meter / storage niches.',
                 'FIXED', NULL, NULL,   6500,  11000,  18000,  28000, 2, TRUE, now(), now());

            -- ── Plumbing Minor Works (FIXED) ──────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), plmb_id::TEXT, 'Plumbing Minor Works',
                 'Extra water / drain points', 'Allowance for 2 extra points.',
                 'FIXED', NULL, NULL,   4500,   7500,  12000,  18000, 1, TRUE, now(), now()),
                (gen_random_uuid(), plmb_id::TEXT, 'Plumbing Minor Works',
                 'Fixture swap / minor repair','Mixer, WC, or trap adjustment pack.',
                 'FIXED', NULL, NULL,   3500,   6500,  10000,  16000, 2, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'FULL_HOME_COMMON'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'FULL_HOME_COMMON'")
