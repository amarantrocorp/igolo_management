"""Seed Balcony into catalog_rooms, room_items, and variants.

Revision ID: x7y8z9a0b1c2
Revises: w6x7y8z9a0b1
Create Date: 2026-05-17

Items (8 total):
  1. Balcony Storage / Seating  (4 — FIXED)
  2. Deck / Outdoor Flooring     (3 — AREA 10×6)
  3. Railing / Safety            (3 — 2×AREA running ft, 1×FIXED)
  4. Green Wall / Planters       (2 — 1×AREA 6×5, 1×FIXED)
  5. Shade / Pergola             (2 — FIXED)
  6. Privacy Screen              (2 — AREA: 8×5 and 10×1 running ft)
  7. Outdoor Lighting            (2 — FIXED)
  8. Drainage / Slope Correction (1 — AREA 10×6)
"""

from alembic import op

revision = "x7y8z9a0b1c2"
down_revision = "w6x7y8z9a0b1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO catalog_rooms
            (id, catalog_ref_id, room_name, category, min_sqft, max_sqft,
             description, created_at, updated_at)
        VALUES
            (gen_random_uuid(), 'BALCONY', 'Balcony', 'Outdoor', 20, 200,
             'Outdoor storage, seating, planter, flooring and feature wall.',
             now(), now())
        ON CONFLICT (catalog_ref_id) DO NOTHING
        """
    )

    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'BALCONY'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'BALCONY'")

    op.execute(
        """
        DO $$
        DECLARE
            seat_id  UUID;
            deck_id  UUID;
            rail_id  UUID;
            grnw_id  UUID;
            shad_id  UUID;
            priv_id  UUID;
            ltng_id  UUID;
            drn_id   UUID;
        BEGIN
            -- ── Room items ────────────────────────────────────────────────────
            INSERT INTO catalog_room_items
                (id, room_ref_id, room_name, item_name, description,
                 icon_name, display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Balcony Storage / Seating',  'Bench, planter, and balcony storage.',            'grid',       1, TRUE, now(), now()),
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Deck / Outdoor Flooring',    'Tiles, deck tiles, or SPC outdoor.',              'grid',       2, TRUE, now(), now()),
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Railing / Safety',           'Glass or metal balcony railing.',                 'columns',    3, TRUE, now(), now()),
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Green Wall / Planters',      'Vertical garden and planter systems.',            'grid',       4, TRUE, now(), now()),
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Shade / Pergola',            'Partial shade structure for balcony.',            'grid',       5, TRUE, now(), now()),
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Privacy Screen',             'Louvres, jaali, or sliding screen.',              'grid',       6, TRUE, now(), now()),
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Outdoor Lighting',           'Wall, step, and accent lights for balcony.',      'lightbulb',  7, TRUE, now(), now()),
                (gen_random_uuid(), 'BALCONY', 'Balcony', 'Drainage / Slope Correction','Slope and drain improvements for open balconies.','grid',       8, TRUE, now(), now());

            -- Fetch IDs
            SELECT id INTO seat_id FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Balcony Storage / Seating';
            SELECT id INTO deck_id FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Deck / Outdoor Flooring';
            SELECT id INTO rail_id FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Railing / Safety';
            SELECT id INTO grnw_id FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Green Wall / Planters';
            SELECT id INTO shad_id FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Shade / Pergola';
            SELECT id INTO priv_id FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Privacy Screen';
            SELECT id INTO ltng_id FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Outdoor Lighting';
            SELECT id INTO drn_id  FROM catalog_room_items WHERE room_ref_id = 'BALCONY' AND item_name = 'Drainage / Slope Correction';

            -- ── Balcony Storage / Seating (FIXED) ────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), seat_id::TEXT, 'Balcony Storage / Seating',
                 'Bench + planter + storage', 'Bench + planter unit + storage.',
                 'FIXED', NULL, NULL,  22000,  38000,  65000, 100000, 1, TRUE, now(), now()),
                (gen_random_uuid(), seat_id::TEXT, 'Balcony Storage / Seating',
                 'Built-in bench only',       'Seating bench without full storage.',
                 'FIXED', NULL, NULL,  14000,  24000,  40000,  62000, 2, TRUE, now(), now()),
                (gen_random_uuid(), seat_id::TEXT, 'Balcony Storage / Seating',
                 'Balcony storage wall',      'Vertical storage along one wall.',
                 'FIXED', NULL, NULL,  18000,  32000,  52000,  78000, 3, TRUE, now(), now()),
                (gen_random_uuid(), seat_id::TEXT, 'Balcony Storage / Seating',
                 'Compact lounge seating',    'Low seating for small balconies.',
                 'FIXED', NULL, NULL,  28000,  48000,  78000, 118000, 4, TRUE, now(), now());

            -- ── Deck / Outdoor Flooring (AREA — 10×6 ft) ─────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), deck_id::TEXT, 'Deck / Outdoor Flooring',
                 'Deck / outdoor flooring', 'Default 60 sq.ft. SPC / wooden deck / premium.',
                 'AREA', 10, 6,  15000,  24000,  39000,  57000, 1, TRUE, now(), now()),
                (gen_random_uuid(), deck_id::TEXT, 'Deck / Outdoor Flooring',
                 'Anti-skid outdoor tiles', 'Grip finish for wet balconies.',
                 'AREA', 10, 6,  10800,  16800,  25200,  37200, 2, TRUE, now(), now()),
                (gen_random_uuid(), deck_id::TEXT, 'Deck / Outdoor Flooring',
                 'Wood-look outdoor deck',  'Wood-effect porcelain or composite.',
                 'AREA', 10, 6,  19200,  31200,  49200,  72000, 3, TRUE, now(), now());

            -- ── Railing / Safety (2×AREA running ft + 1×FIXED) ───────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), rail_id::TEXT, 'Railing / Safety',
                 'Glass railing',      '12 ft typical run. SS hardware.',
                 'AREA', 12, 1,  33600,  50400,  74400, 114000, 1, TRUE, now(), now()),
                (gen_random_uuid(), rail_id::TEXT, 'Railing / Safety',
                 'SS railing',         'Stainless vertical / horizontal bars.',
                 'AREA', 12, 1,  14400,  22800,  33600,  50400, 2, TRUE, now(), now()),
                (gen_random_uuid(), rail_id::TEXT, 'Railing / Safety',
                 'Safety mesh / infill','Child-safe mesh or vertical infill panel.',
                 'FIXED', NULL, NULL,   8500,  14000,  22000,  35000, 3, TRUE, now(), now());

            -- ── Green Wall / Planters (1×AREA 6×5 + 1×FIXED) ─────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), grnw_id::TEXT, 'Green Wall / Planters',
                 'Modular green wall',   'Default 30 sq.ft panel system.',
                 'AREA', 6, 5,  13500,  21600,  33000,  49500, 1, TRUE, now(), now()),
                (gen_random_uuid(), grnw_id::TEXT, 'Green Wall / Planters',
                 'Planter ledge run',    'Continuous planter along parapet.',
                 'FIXED', NULL, NULL,   12000,  22000,  36000,  55000, 2, TRUE, now(), now());

            -- ── Shade / Pergola (FIXED) ───────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), shad_id::TEXT, 'Shade / Pergola',
                 'Aluminium pergola',   'Lightweight weather-resistant frame.',
                 'FIXED', NULL, NULL,  45000,  78000, 118000, 175000, 1, TRUE, now(), now()),
                (gen_random_uuid(), shad_id::TEXT, 'Shade / Pergola',
                 'Wood-finish pergola', 'Wood-look or timber pergola.',
                 'FIXED', NULL, NULL,  38000,  68000, 105000, 158000, 2, TRUE, now(), now());

            -- ── Privacy Screen (AREA: 8×5 and 10×1) ──────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), priv_id::TEXT, 'Privacy Screen',
                 'Louvre / jaali screen',  'Default 40 sq.ft privacy screen.',
                 'AREA', 8, 5,  15200,  23200,  35200,  52800, 1, TRUE, now(), now()),
                (gen_random_uuid(), priv_id::TEXT, 'Privacy Screen',
                 'Sliding screen panel',   '10 ft track-mounted sliding screen.',
                 'AREA', 10, 1,  32000,  52000,  78000, 120000, 2, TRUE, now(), now());

            -- ── Outdoor Lighting (FIXED) ──────────────────────────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), ltng_id::TEXT, 'Outdoor Lighting',
                 'Basic outdoor lighting pack', '2 wall lights + 1 step light allowance.',
                 'FIXED', NULL, NULL,   6500,  11000,  18000,  28000, 1, TRUE, now(), now()),
                (gen_random_uuid(), ltng_id::TEXT, 'Outdoor Lighting',
                 'Deck / floor light accents',  'Recessed or surface deck lights.',
                 'FIXED', NULL, NULL,   9500,  16000,  26000,  40000, 2, TRUE, now(), now());

            -- ── Drainage / Slope Correction (AREA — 10×6 ft) ─────────────────
            INSERT INTO catalog_room_item_variants
                (id, room_item_id, item_name, variant_name, description,
                 pricing_type, default_width_ft, default_height_ft,
                 essential_price, standard_price, premium_price, luxury_price,
                 display_order, is_active, created_at, updated_at)
            VALUES
                (gen_random_uuid(), drn_id::TEXT, 'Drainage / Slope Correction',
                 'Slope + drain channel', 'Default 60 sq.ft slope rework allowance.',
                 'AREA', 10, 6,   5100,   8400,  13200,  21000, 1, TRUE, now(), now());

        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM catalog_room_item_variants
        WHERE room_item_id IN (
            SELECT id::TEXT FROM catalog_room_items WHERE room_ref_id = 'BALCONY'
        )
        """
    )
    op.execute("DELETE FROM catalog_room_items WHERE room_ref_id = 'BALCONY'")
    op.execute("DELETE FROM catalog_rooms WHERE catalog_ref_id = 'BALCONY'")
