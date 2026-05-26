"""Seed Pooja Room into catalog_rooms, room_items, and variants.

Revision ID: v5w6x7y8z9a0
Revises: u5v6w7x8y9z0
Create Date: 2026-05-17

Items (9 total):
  1. Pooja Unit          (4 — FIXED)
  2. Pooja Partition     (4 — FIXED)
  3. Pooja Door          (4 — FIXED)
  4. Back Panel          (4 — AREA 5×6)
  5. Storage Drawer      (3 — FIXED)
  6. Lighting            (4 — FIXED)
  7. Bell / Accessories  (3 — FIXED)
  8. Jaali / CNC Panel   (3 — AREA 4×5)
  9. Platform / Counter  (3 — FIXED)
"""

from alembic import op

revision = "v5w6x7y8z9a0"
down_revision = "u5v6w7x8y9z0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Spiritual', 20, 120,
             'Pooja unit, back panel, storage, door, jaali and lighting.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM'")

    op.execute(
        """
        DO $$
        DECLARE
            unit_id  UUID;
            part_id  UUID;
            door_id  UUID;
            back_id  UUID;
            draw_id  UUID;
            lght_id  UUID;
            bell_id  UUID;
            jaal_id  UUID;
            plat_id  UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Pooja Unit',         'Main pooja setup.',                       'home',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Pooja Partition',    'Decorative separation.',                  'columns',     2, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Pooja Door',         'Door for pooja area.',                    'home',        3, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Back Panel',         'Decorative back wall.',                   'grid',        4, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Storage Drawer',     'Storage for pooja items.',                'grid',        5, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Lighting',           'Light setup for pooja unit.',             'lightbulb',   6, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Bell / Accessories', 'Decorative pooja accessories.',           'star',        7, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Jaali / CNC Panel',  'Designer cutwork panel.',                 'grid',        8, TRUE, now(), now()),
                (gen_random_uuid(), 'POOJA_ROOM', 'Pooja Room', 'Platform / Counter', 'Base platform for idols.',                'grid',        9, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO unit_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Pooja Unit';
            SELECT id INTO part_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Pooja Partition';
            SELECT id INTO door_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Pooja Door';
            SELECT id INTO back_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Back Panel';
            SELECT id INTO draw_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Storage Drawer';
            SELECT id INTO lght_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Lighting';
            SELECT id INTO bell_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Bell / Accessories';
            SELECT id INTO jaal_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Jaali / CNC Panel';
            SELECT id INTO plat_id FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM' AND item_name = 'Platform / Counter';

            -- ── Pooja Unit (FIXED) ────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), unit_id::TEXT, 'Pooja Unit',
                 'Wall-mounted pooja unit',  'Wall-hung mandir with storage.',
                 'FIXED', NULL, NULL,  38000,  58000,  88000, 135000, 1, TRUE, now(), now()),
                (gen_random_uuid(), unit_id::TEXT, 'Pooja Unit',
                 'Floor-mounted pooja unit', 'Floor-standing mandir with kick.',
                 'FIXED', NULL, NULL,  48000,  72000, 108000, 165000, 2, TRUE, now(), now()),
                (gen_random_uuid(), unit_id::TEXT, 'Pooja Unit',
                 'Full-height pooja unit',   'Full wall mandir composition.',
                 'FIXED', NULL, NULL,  65000,  98000, 148000, 225000, 3, TRUE, now(), now()),
                (gen_random_uuid(), unit_id::TEXT, 'Pooja Unit',
                 'Compact pooja unit',       'Small footprint mandir.',
                 'FIXED', NULL, NULL,  28000,  45000,  68000, 105000, 4, TRUE, now(), now());

            -- ── Pooja Partition (FIXED) ───────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), part_id::TEXT, 'Pooja Partition',
                 'Wooden jaali partition', 'Wood jaali screen.',
                 'FIXED', NULL, NULL,  22000,  38000,  58000,  92000, 1, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Pooja Partition',
                 'CNC partition',          'CNC cut partition panel.',
                 'FIXED', NULL, NULL,  28000,  48000,  72000, 112000, 2, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Pooja Partition',
                 'Glass partition',        'Glass pooja divider.',
                 'FIXED', NULL, NULL,  35000,  58000,  88000, 135000, 3, TRUE, now(), now()),
                (gen_random_uuid(), part_id::TEXT, 'Pooja Partition',
                 'Metal frame partition',  'MS / aluminium frame screen.',
                 'FIXED', NULL, NULL,  32000,  55000,  85000, 128000, 4, TRUE, now(), now());

            -- ── Pooja Door (FIXED) ────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), door_id::TEXT, 'Pooja Door',
                 'Wooden door',       'Solid / frame wooden door.',
                 'FIXED', NULL, NULL,  18000,  32000,  48000,  72000, 1, TRUE, now(), now()),
                (gen_random_uuid(), door_id::TEXT, 'Pooja Door',
                 'Glass door',        'Glass mandir door.',
                 'FIXED', NULL, NULL,  22000,  38000,  58000,  88000, 2, TRUE, now(), now()),
                (gen_random_uuid(), door_id::TEXT, 'Pooja Door',
                 'CNC door',          'CNC pattern door.',
                 'FIXED', NULL, NULL,  28000,  48000,  72000, 108000, 3, TRUE, now(), now()),
                (gen_random_uuid(), door_id::TEXT, 'Pooja Door',
                 'Bell door design',  'Traditional bell motif door.',
                 'FIXED', NULL, NULL,  32000,  52000,  78000, 118000, 4, TRUE, now(), now());

            -- ── Back Panel (AREA — 5×6 ft) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), back_id::TEXT, 'Back Panel',
                 'Laminate back panel',  '5×6 ft mandir back.',
                 'AREA', 5, 6,  23400,  33600,  49500,  73500, 1, TRUE, now(), now()),
                (gen_random_uuid(), back_id::TEXT, 'Back Panel',
                 'Jaali back panel',     'Jaali feature back.',
                 'AREA', 5, 6,  27600,  39600,  58500,  87000, 2, TRUE, now(), now()),
                (gen_random_uuid(), back_id::TEXT, 'Back Panel',
                 'Backlit back panel',   'LED back mandir panel.',
                 'AREA', 5, 6,  33000,  47400,  70500, 105000, 3, TRUE, now(), now()),
                (gen_random_uuid(), back_id::TEXT, 'Back Panel',
                 'Stone/PU back panel',  'Stone-look or PU feature.',
                 'AREA', 5, 6,  31500,  45600,  67500, 100500, 4, TRUE, now(), now());

            -- ── Storage Drawer (FIXED) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), draw_id::TEXT, 'Storage Drawer',
                 'Single drawer',    'One drawer below mandir.',
                 'FIXED', NULL, NULL,   8500,  14000,  22000,  35000, 1, TRUE, now(), now()),
                (gen_random_uuid(), draw_id::TEXT, 'Storage Drawer',
                 'Double drawer',    'Two-drawer mandir base.',
                 'FIXED', NULL, NULL,  12000,  20000,  32000,  48000, 2, TRUE, now(), now()),
                (gen_random_uuid(), draw_id::TEXT, 'Storage Drawer',
                 'Drawer + cabinet', 'Drawer with side cabinet.',
                 'FIXED', NULL, NULL,  18000,  28000,  42000,  62000, 3, TRUE, now(), now());

            -- ── Lighting (FIXED) ──────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), lght_id::TEXT, 'Lighting',
                 'Spot light',       'Focus spots on idols.',
                 'FIXED', NULL, NULL,   4500,   8500,  14000,  24000, 1, TRUE, now(), now()),
                (gen_random_uuid(), lght_id::TEXT, 'Lighting',
                 'Backlight',        'Backlit mandir glow.',
                 'FIXED', NULL, NULL,   8500,  15000,  25000,  40000, 2, TRUE, now(), now()),
                (gen_random_uuid(), lght_id::TEXT, 'Lighting',
                 'Profile light',    'Profile LED in mandir.',
                 'FIXED', NULL, NULL,  10000,  18000,  28000,  45000, 3, TRUE, now(), now()),
                (gen_random_uuid(), lght_id::TEXT, 'Lighting',
                 'Diya light setup', 'Warm diya-style LED.',
                 'FIXED', NULL, NULL,   3500,   6500,  11000,  18000, 4, TRUE, now(), now());

            -- ── Bell / Accessories (FIXED) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bell_id::TEXT, 'Bell / Accessories',
                 'Bell fitting',        'Brass / metal bell.',
                 'FIXED', NULL, NULL,  2500,  5500,   9500, 16000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bell_id::TEXT, 'Bell / Accessories',
                 'Brass accessories',   'Brass plates / bells set.',
                 'FIXED', NULL, NULL,  4500,  8500,  14000, 24000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bell_id::TEXT, 'Bell / Accessories',
                 'Decorative hanging',  'Toran / hanging decor.',
                 'FIXED', NULL, NULL,  3500,  6500,  11000, 18000, 3, TRUE, now(), now());

            -- ── Jaali / CNC Panel (AREA — 4×5 ft) ────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), jaal_id::TEXT, 'Jaali / CNC Panel',
                 'Simple jaali',           '4×5 ft jaali panel.',
                 'AREA', 4, 5,  14400,  21000,  31000,  46000, 1, TRUE, now(), now()),
                (gen_random_uuid(), jaal_id::TEXT, 'Jaali / CNC Panel',
                 'CNC design panel',       'Intricate CNC panel.',
                 'AREA', 4, 5,  17600,  25600,  38000,  56000, 2, TRUE, now(), now()),
                (gen_random_uuid(), jaal_id::TEXT, 'Jaali / CNC Panel',
                 'Premium detailed jaali', 'Fine jaali composition.',
                 'AREA', 4, 5,  21000,  30400,  45000,  67000, 3, TRUE, now(), now());

            -- ── Platform / Counter (FIXED) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), plat_id::TEXT, 'Platform / Counter',
                 'Basic platform',       'Laminate platform slab.',
                 'FIXED', NULL, NULL,  12000,  22000,  35000,  55000, 1, TRUE, now(), now()),
                (gen_random_uuid(), plat_id::TEXT, 'Platform / Counter',
                 'Platform with drawer', 'Platform + base drawer.',
                 'FIXED', NULL, NULL,  18000,  32000,  48000,  72000, 2, TRUE, now(), now()),
                (gen_random_uuid(), plat_id::TEXT, 'Platform / Counter',
                 'Stone top platform',   'Granite / quartz platform top.',
                 'FIXED', NULL, NULL,  28000,  45000,  68000, 102000, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'POOJA_ROOM'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'POOJA_ROOM'")
