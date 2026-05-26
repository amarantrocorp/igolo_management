"""Update Foyer room item variants: AREA pricing with correct default dimensions.

Revision ID: l6m7n8o9p0q1
Revises: k5l6m7n8o9p0
Create Date: 2026-05-17

Items updated:
  Console Unit
    Basic console              5 × 2    = 10 sqft
    Console with drawer        5.5 × 2  = 11 sqft
    Floating console           5.5 × 2  = 11 sqft
    Designer console w/ panel  5.5 × 4  = 22 sqft

  Mirror Panel
    Plain mirror panel         4 × 6    = 24 sqft  (already AREA — no change)
    Framed mirror              4 × 2.5  = 10 sqft
    Backlit mirror panel       4 × 3    = 12 sqft

  Wall Paneling                 8 × 7   = 56 sqft  (already AREA — no change)

  Partition
    Simple partition            6 × 3    = 18 sqft
    Display partition           5.5 × 4  = 22 sqft
    Jaali partition             5 × 4    = 20 sqft
    Glass partition             6 × 4    = 24 sqft
    Metal + wood partition      6.5 × 4  = 26 sqft

  Seating Bench
    Basic bench                 3 × 2    =  6 sqft
    Bench with storage          5 × 2    = 10 sqft
    Cushioned bench             4 × 2    =  8 sqft

  Key Holder / Utility Shelf
    Wall key holder             2 × 1.5  =  3 sqft
    Shelf with hooks            2 × 2    =  4 sqft
    Drawer organizer            2.5 × 2  =  5 sqft
"""

from alembic import op

revision = "l6m7n8o9p0q1"
down_revision = "k5l6m7n8o9p0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        DO $$
        DECLARE
            console_id UUID;
            mirror_id  UUID;
            part_id    UUID;
            bench_id   UUID;
            key_id     UUID;
        BEGIN
            SELECT id INTO console_id FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Console Unit'            LIMIT 1;
            SELECT id INTO mirror_id  FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Mirror Panel'            LIMIT 1;
            SELECT id INTO part_id    FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Partition'               LIMIT 1;
            SELECT id INTO bench_id   FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Seating Bench'           LIMIT 1;
            SELECT id INTO key_id     FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Key Holder / Utility Shelf' LIMIT 1;

            -- ── Console Unit ──────────────────────────────────────────────────
            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 5,   default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = console_id::TEXT AND variant_name = 'Basic console';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 5.5, default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = console_id::TEXT AND variant_name = 'Console with drawer';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 5.5, default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = console_id::TEXT AND variant_name = 'Floating console';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 5.5, default_height_ft = 4,   updated_at = now()
            WHERE room_item_id = console_id::TEXT AND variant_name = 'Designer console with wall panel';

            -- ── Mirror Panel ──────────────────────────────────────────────────
            -- Plain mirror panel already AREA 4×6=24 — skip
            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 4,   default_height_ft = 2.5, updated_at = now()
            WHERE room_item_id = mirror_id::TEXT AND variant_name = 'Framed mirror';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 4,   default_height_ft = 3,   updated_at = now()
            WHERE room_item_id = mirror_id::TEXT AND variant_name = 'Backlit mirror panel';

            -- Wall Paneling already AREA 8×7=56 — skip

            -- ── Partition ─────────────────────────────────────────────────────
            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 6,   default_height_ft = 3,   updated_at = now()
            WHERE room_item_id = part_id::TEXT AND variant_name = 'Simple partition';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 5.5, default_height_ft = 4,   updated_at = now()
            WHERE room_item_id = part_id::TEXT AND variant_name = 'Display partition';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 5,   default_height_ft = 4,   updated_at = now()
            WHERE room_item_id = part_id::TEXT AND variant_name = 'Jaali partition';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 6,   default_height_ft = 4,   updated_at = now()
            WHERE room_item_id = part_id::TEXT AND variant_name = 'Glass partition';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 6.5, default_height_ft = 4,   updated_at = now()
            WHERE room_item_id = part_id::TEXT AND variant_name = 'Metal + wood partition';

            -- ── Seating Bench ─────────────────────────────────────────────────
            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 3,   default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = bench_id::TEXT AND variant_name = 'Basic bench';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 5,   default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = bench_id::TEXT AND variant_name = 'Bench with storage';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 4,   default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = bench_id::TEXT AND variant_name = 'Cushioned bench';

            -- ── Key Holder / Utility Shelf ────────────────────────────────────
            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 2,   default_height_ft = 1.5, updated_at = now()
            WHERE room_item_id = key_id::TEXT AND variant_name = 'Wall key holder';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 2,   default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = key_id::TEXT AND variant_name = 'Shelf with hooks';

            UPDATE catalog_room_item_variants
            SET pricing_type = 'AREA', default_width_ft = 2.5, default_height_ft = 2,   updated_at = now()
            WHERE room_item_id = key_id::TEXT AND variant_name = 'Drawer organizer';
        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DO $$
        DECLARE
            console_id UUID;
            mirror_id  UUID;
            part_id    UUID;
            bench_id   UUID;
            key_id     UUID;
        BEGIN
            SELECT id INTO console_id FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Console Unit'            LIMIT 1;
            SELECT id INTO mirror_id  FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Mirror Panel'            LIMIT 1;
            SELECT id INTO part_id    FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Partition'               LIMIT 1;
            SELECT id INTO bench_id   FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Seating Bench'           LIMIT 1;
            SELECT id INTO key_id     FROM catalog_room_items WHERE room_ref_id = 'FOYER' AND item_name = 'Key Holder / Utility Shelf' LIMIT 1;

            UPDATE catalog_room_item_variants
            SET pricing_type = 'FIXED', default_width_ft = NULL, default_height_ft = NULL, updated_at = now()
            WHERE room_item_id IN (
                console_id::TEXT, mirror_id::TEXT, part_id::TEXT, bench_id::TEXT, key_id::TEXT
            )
            AND variant_name NOT IN ('Plain mirror panel');
        END $$;
        """
    )
