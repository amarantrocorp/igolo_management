"""Seed Guest Bedroom into catalog_rooms, room_items, and variants.

Revision ID: r2s3t4u5v6w7
Revises: q1r2s3t4u5v6
Create Date: 2026-05-17

Items (9 total):
  1. Wardrobe            (4 variants — AREA, 7×7 or 7×8)
  2. Queen Bed           (3 variants — FIXED)
  3. Side Table          (3 variants — FIXED)
  4. Dresser             (3 variants — FIXED)
  5. TV Unit             (3 variants — FIXED)
  6. Work Desk           (3 variants — FIXED)
  7. Wall Panel          (3 variants — AREA, 8×7 or 10×8)
  8. False Ceiling       (3 variants — AREA 10×10)
  9. Painting/Wallpaper  (3 variants — AREA, 12×10 or 10×8)
"""

from alembic import op

revision = "r2s3t4u5v6w7"
down_revision = "q1r2s3t4u5v6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom', 'Bedroom', 80, 200,
             'Practical wardrobe, queen bed, side tables and optional TV/work desk.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM'")

    op.execute(
        """
        DO $$
        DECLARE
            ward_id  UUID;
            bed_id   UUID;
            side_id  UUID;
            dres_id  UUID;
            tv_id    UUID;
            desk_id  UUID;
            wall_id  UUID;
            ceil_id  UUID;
            wpp_id   UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'Wardrobe',            'Practical guest storage.',                     'grid',       1, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'Queen Bed',           'Guest bed setup.',                             'bed',        2, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'Side Table',          'Compact bedside unit.',                        'table',      3, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'Dresser',             'Optional dressing area.',                      'mirror',     4, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'TV Unit',             'Optional bedroom TV wall.',                    'monitor',    5, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'Work Desk',           'Small working table.',                         'desk',       6, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'Wall Panel',          'Decorative or simple wall finish.',            'layers',     7, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'False Ceiling',       'Ceiling design if required.',                  'layout',     8, TRUE, now(), now()),
                (gen_random_uuid(), 'GUEST_BEDROOM', 'Guest Bedroom',
                 'Painting / Wallpaper','Wall finish.',                                 'paint',      9, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO ward_id FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'Wardrobe';
            SELECT id INTO bed_id  FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'Queen Bed';
            SELECT id INTO side_id FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'Side Table';
            SELECT id INTO dres_id FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'Dresser';
            SELECT id INTO tv_id   FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'TV Unit';
            SELECT id INTO desk_id FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'Work Desk';
            SELECT id INTO wall_id FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'Wall Panel';
            SELECT id INTO ceil_id FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'False Ceiling';
            SELECT id INTO wpp_id  FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM' AND item_name = 'Painting / Wallpaper';

            -- ── Wardrobe (AREA) ───────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Hinged wardrobe',       '7 ft × 7 ft hinged guest wardrobe.',
                 'AREA', 7, 7,  56350,  71050,  90650, 117600, 1, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Sliding wardrobe',      '7 ft × 7 ft sliding guest wardrobe.',
                 'AREA', 7, 7,  57820,  72520,  94080, 121520, 2, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with loft',    'Guest wardrobe with overhead loft.',
                 'AREA', 7, 8,  62720,  79520, 101920, 133280, 3, TRUE, now(), now()),
                (gen_random_uuid(), ward_id::TEXT, 'Wardrobe',
                 'Wardrobe with mirror',  'Mirror shutter guest wardrobe.',
                 'AREA', 7, 7,  59780,  74480,  97020, 126420, 4, TRUE, now(), now());

            -- ── Queen Bed (FIXED) ─────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), bed_id::TEXT, 'Queen Bed',
                 'Queen bed without storage', 'Simple queen frame for guest room.',
                 'FIXED', NULL, NULL,  32000,  48000,  68000,  98000, 1, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Queen Bed',
                 'Queen bed with storage',    'Queen with box / drawer storage.',
                 'FIXED', NULL, NULL,  42000,  58000,  82000, 120000, 2, TRUE, now(), now()),
                (gen_random_uuid(), bed_id::TEXT, 'Queen Bed',
                 'Hydraulic queen bed',       'Hydraulic lift queen storage.',
                 'FIXED', NULL, NULL,  48000,  68000,  95000, 138000, 3, TRUE, now(), now());

            -- ── Side Table (FIXED) ────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Single drawer side table', 'One-drawer guest bedside.',
                 'FIXED', NULL, NULL,  7500, 12500, 19000, 30000, 1, TRUE, now(), now()),
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Open shelf side table',    'Open shelf bedside.',
                 'FIXED', NULL, NULL,  6500, 11000, 17000, 28000, 2, TRUE, now(), now()),
                (gen_random_uuid(), side_id::TEXT, 'Side Table',
                 'Floating side table',      'Wall-mounted guest bedside.',
                 'FIXED', NULL, NULL,  8000, 13500, 21000, 34000, 3, TRUE, now(), now());

            -- ── Dresser (FIXED) ───────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), dres_id::TEXT, 'Dresser',
                 'Mirror dresser',   'Dresser with mirror for guest.',
                 'FIXED', NULL, NULL,  24000,  40000,  62000,  98000, 1, TRUE, now(), now()),
                (gen_random_uuid(), dres_id::TEXT, 'Dresser',
                 'Storage dresser',  'Drawer-heavy dresser.',
                 'FIXED', NULL, NULL,  26000,  42000,  68000, 105000, 2, TRUE, now(), now()),
                (gen_random_uuid(), dres_id::TEXT, 'Dresser',
                 'Floating dresser', 'Wall-mounted guest dresser.',
                 'FIXED', NULL, NULL,  22000,  38000,  60000,  95000, 3, TRUE, now(), now());

            -- ── TV Unit (FIXED) ───────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'Basic TV panel',        'Compact guest TV panel.',
                 'FIXED', NULL, NULL,  28000,  45000,  68000, 105000, 1, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'TV panel with base unit','Guest TV with base storage.',
                 'FIXED', NULL, NULL,  35000,  55000,  82000, 125000, 2, TRUE, now(), now()),
                (gen_random_uuid(), tv_id::TEXT, 'TV Unit',
                 'Compact TV storage',    'Small footprint TV storage wall.',
                 'FIXED', NULL, NULL,  32000,  52000,  78000, 118000, 3, TRUE, now(), now());

            -- ── Work Desk (FIXED) ─────────────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), desk_id::TEXT, 'Work Desk',
                 'Basic desk',        'Simple guest work desk.',
                 'FIXED', NULL, NULL,  12000,  20000,  32000,  52000, 1, TRUE, now(), now()),
                (gen_random_uuid(), desk_id::TEXT, 'Work Desk',
                 'Desk with drawer',  'Desk with pedestal drawers.',
                 'FIXED', NULL, NULL,  16000,  28000,  45000,  72000, 2, TRUE, now(), now()),
                (gen_random_uuid(), desk_id::TEXT, 'Work Desk',
                 'Wall mounted desk', 'Floating guest desk.',
                 'FIXED', NULL, NULL,  14000,  24000,  40000,  65000, 3, TRUE, now(), now());

            -- ── Wall Panel (AREA — mixed dims) ────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wall_id::TEXT, 'Wall Panel',
                 'Laminate panel',  '8×7 ft guest feature.',
                 'AREA',  8, 7,  36400,  51520,  75600, 112000, 1, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Panel',
                 'Fluted panel',    'Fluted guest wall.',
                 'AREA',  8, 7,  43680,  62720,  92400, 137200, 2, TRUE, now(), now()),
                (gen_random_uuid(), wall_id::TEXT, 'Wall Panel',
                 'Wallpaper wall',  'Wallpaper feature for guest room.',
                 'AREA', 10, 8,   7040,  11600,  19200,  32000, 3, TRUE, now(), now());

            -- ── False Ceiling (AREA 10×10) ────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Plain ceiling',      '10×10 ft guest room.',
                 'AREA', 10, 10,  10200, 14000, 19000, 27500, 1, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Cove ceiling',       'Cove ceiling guest room.',
                 'AREA', 10, 10,  13200, 18000, 24800, 35500, 2, TRUE, now(), now()),
                (gen_random_uuid(), ceil_id::TEXT, 'False Ceiling',
                 'Peripheral ceiling', 'Tray peripheral guest ceiling.',
                 'AREA', 10, 10,  14200, 19500, 26500, 38000, 3, TRUE, now(), now());

            -- ── Painting / Wallpaper (AREA — mixed dims) ─────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), wpp_id::TEXT, 'Painting / Wallpaper',
                 'Premium paint',  '12×10 ft guest walls.',
                 'AREA', 12, 10,  3360,  5040,  7680, 11760, 1, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Painting / Wallpaper',
                 'Texture paint',  'Textured guest wall.',
                 'AREA', 12, 10,  5760,  8640, 13200, 20160, 2, TRUE, now(), now()),
                (gen_random_uuid(), wpp_id::TEXT, 'Painting / Wallpaper',
                 'Wallpaper',      'Guest wallpaper accent.',
                 'AREA', 10,  8,  6800, 11200, 18400, 30800, 3, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'GUEST_BEDROOM'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'GUEST_BEDROOM'")
