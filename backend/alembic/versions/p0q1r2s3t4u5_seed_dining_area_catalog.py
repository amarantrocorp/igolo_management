"""Seed Dining Area into catalog_rooms, room_items, and variants.

Revision ID: p0q1r2s3t4u5
Revises: o9p0q1r2s3t4
Create Date: 2026-05-17

Items (8 total):
  1. Crockery Unit           (5 variants — FIXED)
  2. Bar Unit                (3 variants — FIXED)
  3. Dining Wall Panel       (5 variants — AREA 10×7 default)
  4. Mirror Panel            (3 variants — AREA/FIXED mixed)
  5. Storage Cabinet         (3 variants — FIXED)
  6. Display Unit            (3 variants — FIXED)
  7. False Ceiling           (3 variants — AREA 10×10 default)
  8. Pendant / Decorative Light (3 variants — FIXED)
"""

from alembic import op

revision = "p0q1r2s3t4u5"
down_revision = "o9p0q1r2s3t4"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'DINING_AREA', 'Dining Area', 'Dining', 80, 250,
             'Dining wall, crockery, bar unit, storage and decorative panels.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA'")

    op.execute(
        """
        DO $$
        DECLARE
            crock_id  UUID;
            bar_id    UUID;
            wall_id   UUID;
            mirror_id UUID;
            stor_id   UUID;
            disp_id   UUID;
            ceil_id   UUID;
            pend_id   UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'Crockery Unit',             'Storage and display near dining table.',   'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'Bar Unit',                  'Bar storage and display.',                 'grid',        2, TRUE, now(), now()),
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'Dining Wall Panel',         'Feature wall behind dining table.',        'layers',      3, TRUE, now(), now()),
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'Mirror Panel',              'Dining area mirror feature.',              'mirror',      4, TRUE, now(), now()),
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'Storage Cabinet',           'Extra storage for dining essentials.',     'grid',        5, TRUE, now(), now()),
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'Display Unit',              'Decorative open or glass display.',        'grid',        6, TRUE, now(), now()),
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'False Ceiling',             'Ceiling treatment above dining.',          'layout',      7, TRUE, now(), now()),
                (gen_random_uuid(), 'DINING_AREA', 'Dining Area',
                 'Pendant / Decorative Light','Lighting over dining table.',              'lightbulb',   8, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO crock_id  FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'Crockery Unit';
            SELECT id INTO bar_id    FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'Bar Unit';
            SELECT id INTO wall_id   FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'Dining Wall Panel';
            SELECT id INTO mirror_id FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'Mirror Panel';
            SELECT id INTO stor_id   FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'Storage Cabinet';
            SELECT id INTO disp_id   FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'Display Unit';
            SELECT id INTO ceil_id   FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'False Ceiling';
            SELECT id INTO pend_id   FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA' AND item_name = 'Pendant / Decorative Light';

            -- ── Crockery Unit (FIXED) ─────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Basic crockery',              'Buffet-style crockery storage.',
                 'FIXED', NULL, NULL,  42000,  68000, 105000, 168000, 1, TRUE, now(), now()),
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Glass shutter crockery',      'Display-focused glass shutters.',
                 'FIXED', NULL, NULL,  52000,  82000, 128000, 205000, 2, TRUE, now(), now()),
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Tall crockery',               'Full-height dining crockery.',
                 'FIXED', NULL, NULL,  58000,  92000, 145000, 230000, 3, TRUE, now(), now()),
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Crockery with bar counter',   'Crockery integrated with bar.',
                 'FIXED', NULL, NULL,  68000, 108000, 170000, 275000, 4, TRUE, now(), now()),
                (gen_random_uuid(), crock_id::TEXT, 'Crockery Unit',
                 'Crockery with backlit display','Backlit display niches.',
                 'FIXED', NULL, NULL,  72000, 115000, 182000, 290000, 5, TRUE, now(), now());

            -- ── Bar Unit (FIXED) ──────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bar_id::TEXT, 'Bar Unit',
                 'Compact bar unit',      'Small wall bar.',
                 'FIXED', NULL, NULL,  28000,  48000,  78000, 125000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bar_id::TEXT, 'Bar Unit',
                 'Tall bar unit',         'Full-height bar storage.',
                 'FIXED', NULL, NULL,  38000,  62000,  98000, 158000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bar_id::TEXT, 'Bar Unit',
                 'Bar + crockery combo',  'Combined bar and crockery wall.',
                 'FIXED', NULL, NULL,  65000, 105000, 168000, 270000, 3, TRUE, now(), now());

            -- ── Dining Wall Panel (AREA 10×7 default) ────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Dining Wall Panel',
                 'Laminate panel',        '10 ft × 7 ft default.',
                 'AREA', 10, 7,  52500,  73500, 108500, 161000, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Dining Wall Panel',
                 'Fluted panel',          'Fluted dining feature wall.',
                 'AREA', 10, 7,  61600,  85400, 124600, 182000, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Dining Wall Panel',
                 'Mirror panel',          'Mirror feature dining wall.',
                 'AREA', 10, 7,  57400,  82600, 122500, 178500, 3, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Dining Wall Panel',
                 'Veneer/PU panel',       'Veneer or PU painted feature.',
                 'AREA', 10, 7,  64400,  92400, 134400, 199500, 4, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Dining Wall Panel',
                 'Marble laminate panel', 'Marble-look laminate feature.',
                 'AREA', 10, 7,  54600,  78400, 115500, 171500, 5, TRUE, now(), now());

            -- ── Mirror Panel (AREA for plain, FIXED for framed/backlit) ───────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), mirror_id::TEXT, 'Mirror Panel',
                 'Plain mirror',    '4×6 ft default mirror wall.',
                 'AREA',  4, 6,  7200, 10800, 16320, 25200, 1, TRUE, now(), now()),
                (gen_random_uuid(), mirror_id::TEXT, 'Mirror Panel',
                 'Framed mirror',   'Decorative framed mirror.',
                 'FIXED', NULL, NULL, 12000, 22000, 38000,  62000, 2, TRUE, now(), now()),
                (gen_random_uuid(), mirror_id::TEXT, 'Mirror Panel',
                 'Backlit mirror',  'Mirror with backlight.',
                 'FIXED', NULL, NULL, 22000, 38000, 58000,  95000, 3, TRUE, now(), now());

            -- ── Storage Cabinet (FIXED) ───────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), stor_id::TEXT, 'Storage Cabinet',
                 'Low height cabinet',    'Buffet-height storage.',
                 'FIXED', NULL, NULL,  28000,  48000,  78000, 125000, 1, TRUE, now(), now()),
                (gen_random_uuid(), stor_id::TEXT, 'Storage Cabinet',
                 'Tall cabinet',          'Full-height dining storage.',
                 'FIXED', NULL, NULL,  35000,  58000,  92000, 148000, 2, TRUE, now(), now()),
                (gen_random_uuid(), stor_id::TEXT, 'Storage Cabinet',
                 'Glass shutter cabinet', 'Glass door dining storage.',
                 'FIXED', NULL, NULL,  42000,  68000, 108000, 175000, 3, TRUE, now(), now());

            -- ── Display Unit (FIXED) ──────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), disp_id::TEXT, 'Display Unit',
                 'Open display',    'Open shelving display.',
                 'FIXED', NULL, NULL,  22000,  38000,  62000, 102000, 1, TRUE, now(), now()),
                (gen_random_uuid(), disp_id::TEXT, 'Display Unit',
                 'Glass display',   'Glass display unit.',
                 'FIXED', NULL, NULL,  32000,  55000,  88000, 145000, 2, TRUE, now(), now()),
                (gen_random_uuid(), disp_id::TEXT, 'Display Unit',
                 'Backlit display', 'Backlit niche display.',
                 'FIXED', NULL, NULL,  38000,  62000,  98000, 158000, 3, TRUE, now(), now());

            -- ── False Ceiling (AREA 10×10 default) ───────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Plain ceiling',      '10×10 ft dining zone.',
                 'AREA', 10, 10,  10500, 14500, 19500, 28000, 1, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Cove ceiling',       'Cove detail above dining.',
                 'AREA', 10, 10,  13500, 18500, 25500, 36500, 2, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Peripheral ceiling', 'Tray ceiling above dining.',
                 'AREA', 10, 10,  14500, 19800, 27000, 38500, 3, TRUE, now(), now());

            -- ── Pendant / Decorative Light (FIXED) ───────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), pend_id::TEXT, 'Pendant / Decorative Light',
                 'Single pendant',  'One pendant over table.',
                 'FIXED', NULL, NULL,  4500,  9000, 18000,  35000, 1, TRUE, now(), now()),
                (gen_random_uuid(), pend_id::TEXT, 'Pendant / Decorative Light',
                 'Cluster pendant', 'Multi-light cluster.',
                 'FIXED', NULL, NULL, 12000, 22000, 38000,  65000, 2, TRUE, now(), now()),
                (gen_random_uuid(), pend_id::TEXT, 'Pendant / Decorative Light',
                 'Linear pendant',  'Linear light over table.',
                 'FIXED', NULL, NULL, 10000, 18000, 32000,  55000, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'DINING_AREA'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'DINING_AREA'")
