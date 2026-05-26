"""Seed Utility into catalog_rooms, room_items, and variants.

Revision ID: u5v6w7x8y9z0
Revises: t4u5v6w7x8y9
Create Date: 2026-05-17

Items (7 total):
  1. Utility Cabinet         (3 — AREA running ft)
  2. Washing Machine Cabinet (3 — FIXED)
  3. Sink Cabinet            (3 — AREA running ft)
  4. Tall Storage            (3 — FIXED)
  5. Overhead Storage        (3 — AREA running ft)
  6. Open Shelves            (2 — AREA running ft)
  7. Cleaning Item Storage   (3 — FIXED)
"""

from alembic import op

revision = "u5v6w7x8y9z0"
down_revision = "t4u5v6w7x8y9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'UTILITY', 'Utility', 'Utility', 30, 120,
             'Laundry, sink, cleaning storage and utility cabinets.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'UTILITY'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'UTILITY'")

    op.execute(
        """
        DO $$
        DECLARE
            util_id  UUID;
            wm_id    UUID;
            sink_id  UUID;
            tall_id  UUID;
            over_id  UUID;
            open_id  UUID;
            cln_id   UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'UTILITY', 'Utility', 'Utility Cabinet',         'Storage for utility essentials.',            'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'UTILITY', 'Utility', 'Washing Machine Cabinet', 'Unit around washing machine.',               'grid',        2, TRUE, now(), now()),
                (gen_random_uuid(), 'UTILITY', 'Utility', 'Sink Cabinet',            'Storage below utility sink.',                'grid',        3, TRUE, now(), now()),
                (gen_random_uuid(), 'UTILITY', 'Utility', 'Tall Storage',            'Tall storage for cleaning items.',           'grid',        4, TRUE, now(), now()),
                (gen_random_uuid(), 'UTILITY', 'Utility', 'Overhead Storage',        'Upper storage in utility.',                  'grid',        5, TRUE, now(), now()),
                (gen_random_uuid(), 'UTILITY', 'Utility', 'Open Shelves',            'Open utility shelves.',                      'grid',        6, TRUE, now(), now()),
                (gen_random_uuid(), 'UTILITY', 'Utility', 'Cleaning Item Storage',   'Dedicated storage for cleaning materials.',  'grid',        7, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO util_id  FROM catalog_room_items WHERE room_ref_id = 'UTILITY' AND item_name = 'Utility Cabinet';
            SELECT id INTO wm_id    FROM catalog_room_items WHERE room_ref_id = 'UTILITY' AND item_name = 'Washing Machine Cabinet';
            SELECT id INTO sink_id  FROM catalog_room_items WHERE room_ref_id = 'UTILITY' AND item_name = 'Sink Cabinet';
            SELECT id INTO tall_id  FROM catalog_room_items WHERE room_ref_id = 'UTILITY' AND item_name = 'Tall Storage';
            SELECT id INTO over_id  FROM catalog_room_items WHERE room_ref_id = 'UTILITY' AND item_name = 'Overhead Storage';
            SELECT id INTO open_id  FROM catalog_room_items WHERE room_ref_id = 'UTILITY' AND item_name = 'Open Shelves';
            SELECT id INTO cln_id   FROM catalog_room_items WHERE room_ref_id = 'UTILITY' AND item_name = 'Cleaning Item Storage';

            -- ── Utility Cabinet (AREA — running ft × 1) ──────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), util_id::TEXT, 'Utility Cabinet',
                 'Base utility cabinet',    '6 ft default. Sink, washing machine cover, storage.',
                 'AREA', 6, 1,   60000,   90000,  132000,  192000, 1, TRUE, now(), now()),
                (gen_random_uuid(), util_id::TEXT, 'Utility Cabinet',
                 'Wall utility cabinet',    '4 ft wall utility run.',
                 'AREA', 4, 1,   30000,   44000,   64000,   96000, 2, TRUE, now(), now()),
                (gen_random_uuid(), util_id::TEXT, 'Utility Cabinet',
                 'Closed utility storage',  '6 ft closed utility run.',
                 'AREA', 6, 1,   66000,   96000,  144000,  210000, 3, TRUE, now(), now());

            -- ── Washing Machine Cabinet (FIXED) ───────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wm_id::TEXT, 'Washing Machine Cabinet',
                 'Open washing machine cabinet',      'Open surround with shelf.',
                 'FIXED', NULL, NULL,  18000,  28000,  42000,  62000, 1, TRUE, now(), now()),
                (gen_random_uuid(), wm_id::TEXT, 'Washing Machine Cabinet',
                 'Covered washing machine cabinet',   'Shuttered WM enclosure.',
                 'FIXED', NULL, NULL,  28000,  42000,  62000,  92000, 2, TRUE, now(), now()),
                (gen_random_uuid(), wm_id::TEXT, 'Washing Machine Cabinet',
                 'Washing machine + storage unit',    'WM bay with side storage.',
                 'FIXED', NULL, NULL,  38000,  55000,  82000, 120000, 3, TRUE, now(), now());

            -- ── Sink Cabinet (AREA — 3 running ft × 1) ───────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), sink_id::TEXT, 'Sink Cabinet',
                 'Basic sink cabinet',           '3 ft under-sink.',
                 'AREA', 3, 1,  19500,  30000,  45000,  66000, 1, TRUE, now(), now()),
                (gen_random_uuid(), sink_id::TEXT, 'Sink Cabinet',
                 'Water-resistant sink cabinet', '3 ft WR body.',
                 'AREA', 3, 1,  25500,  39000,  57000,  84000, 2, TRUE, now(), now()),
                (gen_random_uuid(), sink_id::TEXT, 'Sink Cabinet',
                 'Sink cabinet with shelves',    '3 ft open + closed mix.',
                 'AREA', 3, 1,  23400,  36000,  54000,  78000, 3, TRUE, now(), now());

            -- ── Tall Storage (FIXED) ──────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tall_id::TEXT, 'Tall Storage',
                 'Basic tall storage',        'Tall cleaning cabinet.',
                 'FIXED', NULL, NULL,  22000,  35000,  52000,  78000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tall_id::TEXT, 'Tall Storage',
                 'Broom storage',             'Tall narrow broom cupboard.',
                 'FIXED', NULL, NULL,  18000,  28000,  42000,  62000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tall_id::TEXT, 'Tall Storage',
                 'Tall storage with shelves', 'Adjustable shelf tall unit.',
                 'FIXED', NULL, NULL,  24000,  38000,  56000,  85000, 3, TRUE, now(), now());

            -- ── Overhead Storage (AREA — 4 running ft × 1) ───────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), over_id::TEXT, 'Overhead Storage',
                 'Basic overhead cabinet',  '4 ft overhead run.',
                 'AREA', 4, 1,  22000,  32800,  48000,  72000, 1, TRUE, now(), now()),
                (gen_random_uuid(), over_id::TEXT, 'Overhead Storage',
                 'Closed overhead storage', '4 ft closed overhead.',
                 'AREA', 4, 1,  27200,  40000,  60000,  88000, 2, TRUE, now(), now()),
                (gen_random_uuid(), over_id::TEXT, 'Overhead Storage',
                 'Loft storage',            '4 ft loft above wall.',
                 'AREA', 4, 1,  19200,  28800,  42000,  60000, 3, TRUE, now(), now());

            -- ── Open Shelves (AREA — 4 running ft × 1) ───────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), open_id::TEXT, 'Open Shelves',
                 'Basic open shelves',   '4 ft open shelf run.',
                 'AREA', 4, 1,  14000,  22000,  32800,  48000, 1, TRUE, now(), now()),
                (gen_random_uuid(), open_id::TEXT, 'Open Shelves',
                 'Adjustable shelves',   '4 ft adjustable pin shelves.',
                 'AREA', 4, 1,  16800,  26000,  39200,  58000, 2, TRUE, now(), now());

            -- ── Cleaning Item Storage (FIXED) ─────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), cln_id::TEXT, 'Cleaning Item Storage',
                 'Broom holder unit',          'Tall broom / mop organiser.',
                 'FIXED', NULL, NULL,  12000,  20000,  32000,  48000, 1, TRUE, now(), now()),
                (gen_random_uuid(), cln_id::TEXT, 'Cleaning Item Storage',
                 'Mop storage unit',           'Wet mop concealed storage.',
                 'FIXED', NULL, NULL,  15000,  25000,  40000,  62000, 2, TRUE, now(), now()),
                (gen_random_uuid(), cln_id::TEXT, 'Cleaning Item Storage',
                 'Cleaning chemicals storage', 'Ventilated chemical cupboard.',
                 'FIXED', NULL, NULL,  18000,  28000,  45000,  68000, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'UTILITY'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'UTILITY'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'UTILITY'")
