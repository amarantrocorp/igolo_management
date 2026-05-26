"""Seed Bathroom / Vanity into catalog_rooms, room_items, and variants.

Revision ID: w6x7y8z9a0b1
Revises: v5w6x7y8z9a0
Create Date: 2026-05-17

Items (7 total):
  1. Vanity Unit              (4 — AREA 6×1 running ft)
  2. Mirror Cabinet           (3 — FIXED)
  3. Under-Sink Storage       (3 — FIXED)
  4. Tall Bathroom Storage    (3 — FIXED)
  5. Backlit Mirror           (3 — FIXED)
  6. Countertop               (3 — AREA 5×2)
  7. Glass Partition          (4 — AREA 4×6)
"""

from alembic import op

revision = "w6x7y8z9a0b1"
down_revision = "v5w6x7y8z9a0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Bathroom', 20, 120,
             'Vanity cabinet, mirror, glass partition and bathroom storage.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'BATHROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'BATHROOM'")

    op.execute(
        """
        DO $$
        DECLARE
            van_id   UUID;
            mir_id   UUID;
            und_id   UUID;
            tall_id  UUID;
            bli_id   UUID;
            ctr_id   UUID;
            gls_id   UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Vanity Unit',           'Under-counter bathroom storage.',  'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Mirror Cabinet',        'Mirror with storage.',             'grid',        2, TRUE, now(), now()),
                (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Under-Sink Storage',    'Storage below sink.',              'grid',        3, TRUE, now(), now()),
                (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Tall Bathroom Storage', 'Vertical bathroom storage.',       'grid',        4, TRUE, now(), now()),
                (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Backlit Mirror',        'Decorative mirror lighting.',      'grid',        5, TRUE, now(), now()),
                (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Countertop',            'Vanity counter surface.',          'grid',        6, TRUE, now(), now()),
                (gen_random_uuid(), 'BATHROOM', 'Bathroom / Vanity', 'Glass Partition',       'Shower/toilet partition.',         'columns',     7, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO van_id  FROM catalog_room_items WHERE room_ref_id = 'BATHROOM' AND item_name = 'Vanity Unit';
            SELECT id INTO mir_id  FROM catalog_room_items WHERE room_ref_id = 'BATHROOM' AND item_name = 'Mirror Cabinet';
            SELECT id INTO und_id  FROM catalog_room_items WHERE room_ref_id = 'BATHROOM' AND item_name = 'Under-Sink Storage';
            SELECT id INTO tall_id FROM catalog_room_items WHERE room_ref_id = 'BATHROOM' AND item_name = 'Tall Bathroom Storage';
            SELECT id INTO bli_id  FROM catalog_room_items WHERE room_ref_id = 'BATHROOM' AND item_name = 'Backlit Mirror';
            SELECT id INTO ctr_id  FROM catalog_room_items WHERE room_ref_id = 'BATHROOM' AND item_name = 'Countertop';
            SELECT id INTO gls_id  FROM catalog_room_items WHERE room_ref_id = 'BATHROOM' AND item_name = 'Glass Partition';

            -- ── Vanity Unit (AREA — 6 running ft × 1) ────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), van_id::TEXT, 'Vanity Unit',
                 'Wall-mounted vanity',   '6 ft default. Wall-hung body, sink, drawers.',
                 'AREA', 6, 1,   72000,  108000,  168000,  252000, 1, TRUE, now(), now()),
                (gen_random_uuid(), van_id::TEXT, 'Vanity Unit',
                 'Floor-mounted vanity',  '6 ft floor-standing vanity.',
                 'AREA', 6, 1,   66000,  102000,  156000,  240000, 2, TRUE, now(), now()),
                (gen_random_uuid(), van_id::TEXT, 'Vanity Unit',
                 'Vanity with drawers',   'Drawer-heavy 6 ft vanity.',
                 'AREA', 6, 1,   78000,  120000,  180000,  270000, 3, TRUE, now(), now()),
                (gen_random_uuid(), van_id::TEXT, 'Vanity Unit',
                 'Vanity with countertop','6 ft with stone counter.',
                 'AREA', 6, 1,   84000,  132000,  204000,  312000, 4, TRUE, now(), now());

            -- ── Mirror Cabinet (FIXED) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), mir_id::TEXT, 'Mirror Cabinet',
                 'Plain mirror cabinet',        'Shuttered mirror cabinet.',
                 'FIXED', NULL, NULL,  12000,  22000,  35000,  55000, 1, TRUE, now(), now()),
                (gen_random_uuid(), mir_id::TEXT, 'Mirror Cabinet',
                 'Mirror cabinet with shelves', 'Open + mirror mix.',
                 'FIXED', NULL, NULL,  14000,  25000,  40000,  62000, 2, TRUE, now(), now()),
                (gen_random_uuid(), mir_id::TEXT, 'Mirror Cabinet',
                 'Backlit mirror cabinet',      'LED behind mirror doors.',
                 'FIXED', NULL, NULL,  22000,  38000,  58000,  88000, 3, TRUE, now(), now());

            -- ── Under-Sink Storage (FIXED) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), und_id::TEXT, 'Under-Sink Storage',
                 'Basic under-sink storage', 'Simple under-sink cabinet.',
                 'FIXED', NULL, NULL,   8500,  15000,  24000,  38000, 1, TRUE, now(), now()),
                (gen_random_uuid(), und_id::TEXT, 'Under-Sink Storage',
                 'Water-resistant cabinet',  'WR under-sink body.',
                 'FIXED', NULL, NULL,  12000,  20000,  32000,  48000, 2, TRUE, now(), now()),
                (gen_random_uuid(), und_id::TEXT, 'Under-Sink Storage',
                 'Drawer under-sink unit',   'Drawer stack under sink.',
                 'FIXED', NULL, NULL,  15000,  25000,  38000,  58000, 3, TRUE, now(), now());

            -- ── Tall Bathroom Storage (FIXED) ─────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tall_id::TEXT, 'Tall Bathroom Storage',
                 'Open tall unit',   'Open shelf tall tower.',
                 'FIXED', NULL, NULL,  14000,  24000,  38000,  58000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tall_id::TEXT, 'Tall Bathroom Storage',
                 'Closed tall unit', 'Shuttered tall cabinet.',
                 'FIXED', NULL, NULL,  18000,  30000,  46000,  68000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tall_id::TEXT, 'Tall Bathroom Storage',
                 'Mirror tall unit', 'Mirror door tall storage.',
                 'FIXED', NULL, NULL,  22000,  36000,  54000,  82000, 3, TRUE, now(), now());

            -- ── Backlit Mirror (FIXED) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bli_id::TEXT, 'Backlit Mirror',
                 'Round backlit mirror',       'Round LED mirror.',
                 'FIXED', NULL, NULL,   8500,  16000,  26000,  42000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bli_id::TEXT, 'Backlit Mirror',
                 'Rectangular backlit mirror', 'Rect LED mirror.',
                 'FIXED', NULL, NULL,   9500,  18000,  28000,  45000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bli_id::TEXT, 'Backlit Mirror',
                 'Sensor backlit mirror',      'Sensor-activated mirror light.',
                 'FIXED', NULL, NULL,  12000,  22000,  35000,  55000, 3, TRUE, now(), now());

            -- ── Countertop (AREA — 5×2 ft) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ctr_id::TEXT, 'Countertop',
                 'Granite counter',       '5×2 ft vanity top.',
                 'AREA', 5, 2,   4800,   6800,   9800,  14500, 1, TRUE, now(), now()),
                (gen_random_uuid(), ctr_id::TEXT, 'Countertop',
                 'Quartz counter',        '5×2 ft quartz top.',
                 'AREA', 5, 2,   7200,  10200,  14800,  21500, 2, TRUE, now(), now()),
                (gen_random_uuid(), ctr_id::TEXT, 'Countertop',
                 'Solid surface counter', 'Corian-style seamless top.',
                 'AREA', 5, 2,   8800,  12500,  17800,  26000, 3, TRUE, now(), now());

            -- ── Glass Partition (AREA — 4×6 ft) ──────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), gls_id::TEXT, 'Glass Partition',
                 'Fixed glass partition',    '4 ft × 6 ft default. Toughened glass with frame.',
                 'AREA', 4, 6,  10800,  15600,  22800,  33600, 1, TRUE, now(), now()),
                (gen_random_uuid(), gls_id::TEXT, 'Glass Partition',
                 'Sliding glass partition',  '4×6 ft sliding shower glass.',
                 'AREA', 4, 6,  14880,  21120,  30720,  44400, 2, TRUE, now(), now()),
                (gen_random_uuid(), gls_id::TEXT, 'Glass Partition',
                 'Frameless partition',      'Minimal U-channel glass.',
                 'AREA', 4, 6,  17280,  24480,  35520,  52320, 3, TRUE, now(), now()),
                (gen_random_uuid(), gls_id::TEXT, 'Glass Partition',
                 'Frosted glass partition',  'Privacy frosted glass.',
                 'AREA', 4, 6,  13920,  19680,  28800,  42000, 4, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'BATHROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'BATHROOM'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'BATHROOM'")
