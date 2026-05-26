"""Seed Kitchen into catalog_rooms, room_items, and variants.

Revision ID: t4u5v6w7x8y9
Revises: s3t4u5v6w7x8
Create Date: 2026-05-17

Items (18 total):
  1.  Modular Kitchen    (5 — AREA w×1, running ft)
  2.  Base Cabinets      (4 — AREA w×1, running ft)
  3.  Wall Cabinets      (3 — AREA w×1, running ft)
  4.  Tall Unit          (4 — FIXED)
  5.  Loft Storage       (3 — AREA w×1, running ft)
  6.  Pantry Unit        (3 — FIXED)
  7.  Tandem Drawers     (3 — FIXED)
  8.  Cutlery Tray       (3 — FIXED)
  9.  Bottle Pull-out    (3 — FIXED)
 10.  Corner Unit        (3 — FIXED)
 11.  Chimney Panel      (3 — FIXED)
 12.  Hob Cut-out        (2 — FIXED)
 13.  Countertop         (3 — AREA 12×2)
 14.  Backsplash         (3 — AREA 10×2)
 15.  Sink Unit          (3 — AREA w×1, running ft)
 16.  Appliance Unit     (3 — FIXED)
 17.  Profile Shutters   (4 — FIXED)
 18.  Profile Lights     (3 — FIXED)
"""

from alembic import op

revision = "t4u5v6w7x8y9"
down_revision = "s3t4u5v6w7x8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Kitchen', 60, 300,
             'Modular kitchen units, storage, accessories, countertop and lighting.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'KITCHEN'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'KITCHEN'")

    op.execute(
        """
        DO $$
        DECLARE
            mod_id   UUID;
            base_id  UUID;
            wall_id  UUID;
            tall_id  UUID;
            loft_id  UUID;
            pant_id  UUID;
            tand_id  UUID;
            cut_id   UUID;
            bot_id   UUID;
            corn_id  UUID;
            chim_id  UUID;
            hob_id   UUID;
            ctr_id   UUID;
            back_id  UUID;
            sink_id  UUID;
            app_id   UUID;
            prof_id  UUID;
            plight_id UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Modular Kitchen',  'Main kitchen cabinet package.',           'grid',        1, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Base Cabinets',    'Lower kitchen cabinets.',                 'grid',        2, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Wall Cabinets',    'Overhead storage units.',                 'grid',        3, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Tall Unit',        'Full-height storage or appliance unit.',  'grid',        4, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Loft Storage',     'Upper storage above cabinets.',           'grid',        5, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Pantry Unit',      'Grocery and dry storage.',                'grid',        6, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Tandem Drawers',   'Premium drawer storage.',                 'grid',        7, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Cutlery Tray',     'Organized cutlery storage.',              'grid',        8, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Bottle Pull-out',  'Bottle and spice pull-out.',              'grid',        9, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Corner Unit',      'Corner space optimization.',              'grid',       10, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Chimney Panel',    'Paneling around chimney zone.',           'grid',       11, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Hob Cut-out',      'Hob cut-out and support work.',           'grid',       12, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Countertop',       'Kitchen counter surface.',                'grid',       13, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Backsplash',       'Wall finish above counter.',              'layers',     14, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Sink Unit',        'Sink and under-sink area.',               'grid',       15, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Appliance Unit',   'Microwave/oven/appliance storage.',       'grid',       16, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Profile Shutters', 'Premium shutter design.',                 'grid',       17, TRUE, now(), now()),
                (gen_random_uuid(), 'KITCHEN', 'Kitchen', 'Profile Lights',   'Kitchen task and mood lights.',           'lightbulb',  18, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO mod_id    FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Modular Kitchen';
            SELECT id INTO base_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Base Cabinets';
            SELECT id INTO wall_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Wall Cabinets';
            SELECT id INTO tall_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Tall Unit';
            SELECT id INTO loft_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Loft Storage';
            SELECT id INTO pant_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Pantry Unit';
            SELECT id INTO tand_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Tandem Drawers';
            SELECT id INTO cut_id    FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Cutlery Tray';
            SELECT id INTO bot_id    FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Bottle Pull-out';
            SELECT id INTO corn_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Corner Unit';
            SELECT id INTO chim_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Chimney Panel';
            SELECT id INTO hob_id    FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Hob Cut-out';
            SELECT id INTO ctr_id    FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Countertop';
            SELECT id INTO back_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Backsplash';
            SELECT id INTO sink_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Sink Unit';
            SELECT id INTO app_id    FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Appliance Unit';
            SELECT id INTO prof_id   FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Profile Shutters';
            SELECT id INTO plight_id FROM catalog_room_items WHERE room_ref_id = 'KITCHEN' AND item_name = 'Profile Lights';

            -- ── Modular Kitchen (AREA — running ft, height=1) ─────────────────
            -- Prices are per running ft when scaled from default width
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), mod_id::TEXT, 'Modular Kitchen',
                 'Straight Kitchen',  'Single-wall layout, 14 ft default.',
                 'AREA', 14, 1,  252000,  336000,  476000,  672000, 1, TRUE, now(), now()),
                (gen_random_uuid(), mod_id::TEXT, 'Modular Kitchen',
                 'L-Shaped Kitchen',  'Two-wall L layout, 14 ft default.',
                 'AREA', 14, 1,  252000,  336000,  476000,  672000, 2, TRUE, now(), now()),
                (gen_random_uuid(), mod_id::TEXT, 'Modular Kitchen',
                 'U-Shaped Kitchen',  'Three-wall U layout, 14 ft default.',
                 'AREA', 14, 1,  252000,  336000,  476000,  672000, 3, TRUE, now(), now()),
                (gen_random_uuid(), mod_id::TEXT, 'Modular Kitchen',
                 'Parallel Kitchen',  'Two opposite walls, 14 ft default.',
                 'AREA', 14, 1,  252000,  336000,  476000,  672000, 4, TRUE, now(), now()),
                (gen_random_uuid(), mod_id::TEXT, 'Modular Kitchen',
                 'Island Kitchen',    'Island + perimeter, 16 ft default.',
                 'AREA', 16, 1,  288000,  384000,  544000,  768000, 5, TRUE, now(), now());

            -- ── Base Cabinets (AREA — 6 running ft × 1) ──────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), base_id::TEXT, 'Base Cabinets',
                 'Basic shelf cabinet',   '6 ft run open shelf base.',
                 'AREA', 6, 1,  25200,  34800,  49200,  72000, 1, TRUE, now(), now()),
                (gen_random_uuid(), base_id::TEXT, 'Base Cabinets',
                 'Drawer cabinet',        '6 ft drawer stack base.',
                 'AREA', 6, 1,  31200,  43200,  60000,  87000, 2, TRUE, now(), now()),
                (gen_random_uuid(), base_id::TEXT, 'Base Cabinets',
                 'Tandem drawer cabinet', '6 ft tandem drawer base.',
                 'AREA', 6, 1,  40800,  57000,  81000, 114000, 3, TRUE, now(), now()),
                (gen_random_uuid(), base_id::TEXT, 'Base Cabinets',
                 'Sink base cabinet',     '6 ft sink base run.',
                 'AREA', 6, 1,  28800,  40800,  57600,  81000, 4, TRUE, now(), now());

            -- ── Wall Cabinets (AREA — 6 running ft × 1) ──────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wall Cabinets',
                 'Basic wall cabinet',        '6 ft wall run.',
                 'AREA', 6, 1,  22800,  31200,  44400,  63000, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Cabinets',
                 'Glass shutter wall cabinet','6 ft glass wall run.',
                 'AREA', 6, 1,  31200,  43200,  61200,  87000, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Cabinets',
                 'Lift-up shutter cabinet',   '6 ft lift-up wall run.',
                 'AREA', 6, 1,  37200,  51600,  72000, 102000, 3, TRUE, now(), now());

            -- ── Tall Unit (FIXED) ─────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tall_id::TEXT, 'Tall Unit',
                 'Basic tall unit',    'Single tall cabinet module.',
                 'FIXED', NULL, NULL,  28000,  42000,  62000,  92000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tall_id::TEXT, 'Tall Unit',
                 'Pantry tall unit',   'Pull-out friendly pantry tall.',
                 'FIXED', NULL, NULL,  38000,  55000,  82000, 120000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tall_id::TEXT, 'Tall Unit',
                 'Appliance tall unit','Oven / microwave tower.',
                 'FIXED', NULL, NULL,  42000,  60000,  88000, 128000, 3, TRUE, now(), now()),
                (gen_random_uuid(), tall_id::TEXT, 'Tall Unit',
                 'Pull-out tall unit', 'Pull-out larder tall.',
                 'FIXED', NULL, NULL,  48000,  68000,  98000, 145000, 4, TRUE, now(), now());

            -- ── Loft Storage (AREA — 6 running ft × 1) ───────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), loft_id::TEXT, 'Loft Storage',
                 'Kitchen loft',       '6 ft loft run.',
                 'AREA', 6, 1,  16800,  24000,  34800,  51000, 1, TRUE, now(), now()),
                (gen_random_uuid(), loft_id::TEXT, 'Loft Storage',
                 'Overhead loft',      '6 ft overhead loft.',
                 'AREA', 6, 1,  19200,  27600,  39600,  57600, 2, TRUE, now(), now()),
                (gen_random_uuid(), loft_id::TEXT, 'Loft Storage',
                 'Closed loft storage','Fully closed loft run.',
                 'AREA', 6, 1,  21600,  31200,  44400,  64800, 3, TRUE, now(), now());

            -- ── Pantry Unit (FIXED) ───────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), pant_id::TEXT, 'Pantry Unit',
                 'Open pantry',    'Open shelf pantry bay.',
                 'FIXED', NULL, NULL,  22000,  35000,  52000,  78000, 1, TRUE, now(), now()),
                (gen_random_uuid(), pant_id::TEXT, 'Pantry Unit',
                 'Closed pantry',  'Shuttered pantry cabinet.',
                 'FIXED', NULL, NULL,  32000,  48000,  72000, 108000, 2, TRUE, now(), now()),
                (gen_random_uuid(), pant_id::TEXT, 'Pantry Unit',
                 'Pull-out pantry','Pull-out larder pantry.',
                 'FIXED', NULL, NULL,  42000,  62000,  92000, 138000, 3, TRUE, now(), now());

            -- ── Tandem Drawers (FIXED) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tand_id::TEXT, 'Tandem Drawers',
                 'Single tandem drawer','One tandem module.',
                 'FIXED', NULL, NULL,  18000,  28000,  42000,  62000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tand_id::TEXT, 'Tandem Drawers',
                 'Double tandem drawer','Two tandem stacks.',
                 'FIXED', NULL, NULL,  32000,  48000,  72000, 105000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tand_id::TEXT, 'Tandem Drawers',
                 'Deep tandem drawer',  'Deep drawer tandem.',
                 'FIXED', NULL, NULL,  28000,  42000,  62000,  92000, 3, TRUE, now(), now());

            -- ── Cutlery Tray (FIXED) ──────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), cut_id::TEXT, 'Cutlery Tray',
                 'PVC cutlery tray',            'PVC insert tray.',
                 'FIXED', NULL, NULL,  2500,  4500,  7500, 12000, 1, TRUE, now(), now()),
                (gen_random_uuid(), cut_id::TEXT, 'Cutlery Tray',
                 'SS cutlery tray',             'Stainless insert tray.',
                 'FIXED', NULL, NULL,  4500,  7500, 12000, 18000, 2, TRUE, now(), now()),
                (gen_random_uuid(), cut_id::TEXT, 'Cutlery Tray',
                 'Premium modular cutlery tray','Wood / hybrid premium tray.',
                 'FIXED', NULL, NULL,  7500, 12000, 18000, 28000, 3, TRUE, now(), now());

            -- ── Bottle Pull-out (FIXED) ───────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bot_id::TEXT, 'Bottle Pull-out',
                 'Small bottle pull-out',     '150mm pull-out.',
                 'FIXED', NULL, NULL,  8500, 14000, 22000, 35000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bot_id::TEXT, 'Bottle Pull-out',
                 'Tall bottle pull-out',      '300mm tall pull-out.',
                 'FIXED', NULL, NULL, 12000, 20000, 32000, 48000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bot_id::TEXT, 'Bottle Pull-out',
                 'Premium soft-close pull-out','Soft-close bottle system.',
                 'FIXED', NULL, NULL, 16000, 26000, 40000, 62000, 3, TRUE, now(), now());

            -- ── Corner Unit (FIXED) ───────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), corn_id::TEXT, 'Corner Unit',
                 'L-corner shelf',  'Basic L corner shelves.',
                 'FIXED', NULL, NULL,  12000,  20000,  32000,  48000, 1, TRUE, now(), now()),
                (gen_random_uuid(), corn_id::TEXT, 'Corner Unit',
                 'Magic corner',    'Magic corner mechanism.',
                 'FIXED', NULL, NULL,  28000,  42000,  62000,  92000, 2, TRUE, now(), now()),
                (gen_random_uuid(), corn_id::TEXT, 'Corner Unit',
                 'LeMans corner',   'LeMans pull-out corner.',
                 'FIXED', NULL, NULL,  38000,  55000,  82000, 120000, 3, TRUE, now(), now());

            -- ── Chimney Panel (FIXED) ─────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), chim_id::TEXT, 'Chimney Panel',
                 'Basic chimney panel',     'Laminate chimney surround.',
                 'FIXED', NULL, NULL,  12000,  20000,  32000,  48000, 1, TRUE, now(), now()),
                (gen_random_uuid(), chim_id::TEXT, 'Chimney Panel',
                 'Chimney storage cabinet', 'Chimney with storage niches.',
                 'FIXED', NULL, NULL,  22000,  35000,  52000,  78000, 2, TRUE, now(), now()),
                (gen_random_uuid(), chim_id::TEXT, 'Chimney Panel',
                 'Designer chimney panel',  'Feature chimney wall.',
                 'FIXED', NULL, NULL,  35000,  55000,  82000, 125000, 3, TRUE, now(), now());

            -- ── Hob Cut-out (FIXED) ───────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), hob_id::TEXT, 'Hob Cut-out',
                 'Standard hob cut-out',    'Counter hob cut-out standard.',
                 'FIXED', NULL, NULL,  3500,  5500,  8500, 12000, 1, TRUE, now(), now()),
                (gen_random_uuid(), hob_id::TEXT, 'Hob Cut-out',
                 'Hob with support frame',  'Reinforced hob support.',
                 'FIXED', NULL, NULL,  5500,  8500, 12000, 18000, 2, TRUE, now(), now());

            -- ── Countertop (AREA 12×2) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ctr_id::TEXT, 'Countertop',
                 'Granite countertop',        '12×2 ft counter strip.',
                 'AREA', 12, 2,  10080,  13920,  19680,  28800, 1, TRUE, now(), now()),
                (gen_random_uuid(), ctr_id::TEXT, 'Countertop',
                 'Quartz countertop',         '12×2 ft quartz strip.',
                 'AREA', 12, 2,  16320,  22080,  30720,  44400, 2, TRUE, now(), now()),
                (gen_random_uuid(), ctr_id::TEXT, 'Countertop',
                 'Premium stone countertop',  'Premium engineered / stone.',
                 'AREA', 12, 2,  22080,  30720,  42720,  61200, 3, TRUE, now(), now());

            -- ── Backsplash (AREA 10×2) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), back_id::TEXT, 'Backsplash',
                 'Tiles backsplash',       '10×2 ft splash area.',
                 'AREA', 10, 2,   3600,  5200,   7600,  11000, 1, TRUE, now(), now()),
                (gen_random_uuid(), back_id::TEXT, 'Backsplash',
                 'Glass backsplash',       'Painted / clear glass splash.',
                 'AREA', 10, 2,   6400,  9600,  14400,  21600, 2, TRUE, now(), now()),
                (gen_random_uuid(), back_id::TEXT, 'Backsplash',
                 'Quartz/stone backsplash','Quartz upstand splash.',
                 'AREA', 10, 2,  10400, 15600,  23000,  34000, 3, TRUE, now(), now());

            -- ── Sink Unit (AREA — 3 running ft × 1) ──────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), sink_id::TEXT, 'Sink Unit',
                 'Basic sink cabinet',     '3 ft sink base.',
                 'AREA', 3, 1,  19500,  28500,  42000,  60000, 1, TRUE, now(), now()),
                (gen_random_uuid(), sink_id::TEXT, 'Sink Unit',
                 'Under-sink storage',     '3 ft with organisers.',
                 'AREA', 3, 1,  25500,  37500,  54000,  78000, 2, TRUE, now(), now()),
                (gen_random_uuid(), sink_id::TEXT, 'Sink Unit',
                 'Waste bin + sink cabinet','Integrated bin module.',
                 'AREA', 3, 1,  36000,  54000,  78000, 114000, 3, TRUE, now(), now());

            -- ── Appliance Unit (FIXED) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), app_id::TEXT, 'Appliance Unit',
                 'Microwave unit',       'Microwave cavity cabinet.',
                 'FIXED', NULL, NULL,  18000,  28000,  42000,  62000, 1, TRUE, now(), now()),
                (gen_random_uuid(), app_id::TEXT, 'Appliance Unit',
                 'Oven unit',            'Built-in oven cabinet.',
                 'FIXED', NULL, NULL,  28000,  42000,  62000,  92000, 2, TRUE, now(), now()),
                (gen_random_uuid(), app_id::TEXT, 'Appliance Unit',
                 'Microwave + oven tower','Stacked appliance tower.',
                 'FIXED', NULL, NULL,  42000,  62000,  92000, 138000, 3, TRUE, now(), now());

            -- ── Profile Shutters (FIXED) ──────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), prof_id::TEXT, 'Profile Shutters',
                 'G-profile shutter',          'G-profile laminate shutter.',
                 'FIXED', NULL, NULL,  4500,  7500, 12000, 18000, 1, TRUE, now(), now()),
                (gen_random_uuid(), prof_id::TEXT, 'Profile Shutters',
                 'J-profile shutter',          'J-pull profile shutter.',
                 'FIXED', NULL, NULL,  5200,  8600, 13500, 20000, 2, TRUE, now(), now()),
                (gen_random_uuid(), prof_id::TEXT, 'Profile Shutters',
                 'Glass profile shutter',      'Aluminium glass profile shutter.',
                 'FIXED', NULL, NULL,  8500, 14000, 22000, 32000, 3, TRUE, now(), now()),
                (gen_random_uuid(), prof_id::TEXT, 'Profile Shutters',
                 'Handleless profile shutter', 'Handleless channel shutter.',
                 'FIXED', NULL, NULL,  7800, 13000, 20000, 30000, 4, TRUE, now(), now());

            -- ── Profile Lights (FIXED) ────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), plight_id::TEXT, 'Profile Lights',
                 'Under-cabinet profile light','Profile under wall cabinets.',
                 'FIXED', NULL, NULL,  6500, 12000, 20000, 32000, 1, TRUE, now(), now()),
                (gen_random_uuid(), plight_id::TEXT, 'Profile Lights',
                 'Sensor profile light',       'Sensor-activated profile.',
                 'FIXED', NULL, NULL,  9500, 16000, 26000, 40000, 2, TRUE, now(), now()),
                (gen_random_uuid(), plight_id::TEXT, 'Profile Lights',
                 'Shelf profile light',        'Profile in open shelves.',
                 'FIXED', NULL, NULL,  5500, 10000, 16000, 26000, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'KITCHEN'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'KITCHEN'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'KITCHEN'")
