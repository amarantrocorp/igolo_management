"""add room items, variants, and wizard material/finish/hardware tables

Revision ID: g1h2i3j4k5l6
Revises: da929b66dc7c, e2f3a4b5c6d7
Create Date: 2026-05-16 00:00:00.000000

Merges heads da929b66dc7c (add_flat_to_propertytype_enum) and
e2f3a4b5c6d7 (add_pricing_spec_to_furniture_elements), then adds:

  catalog_room_items          — items selectable per room (Shoe Rack, Console, etc.)
  catalog_room_item_variants  — variants with Essential/Standard/Premium/Luxury prices
  catalog_wizard_materials    — board/carcass material options with sqft price adjustments
  catalog_wizard_finishes     — surface finish options with sqft price adjustments
  catalog_wizard_hardware     — hardware tier options with per-item price adjustments
"""

from alembic import op

revision = "g1h2i3j4k5l6"
down_revision = ("da929b66dc7c", "e2f3a4b5c6d7")
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ------------------------------------------------------------------
    # catalog_room_items
    # ------------------------------------------------------------------
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS catalog_room_items (
            id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            room_ref_id VARCHAR(20)  NOT NULL,
            room_name   VARCHAR(255),
            item_name   VARCHAR(255) NOT NULL,
            description TEXT,
            icon_name   VARCHAR(100),
            display_order INTEGER,
            is_active   BOOLEAN NOT NULL DEFAULT TRUE,
            created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_catalog_room_items_room_ref_id "
        "ON catalog_room_items (room_ref_id)"
    )

    # ------------------------------------------------------------------
    # catalog_room_item_variants
    # ------------------------------------------------------------------
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS catalog_room_item_variants (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            room_item_id    VARCHAR(50)  NOT NULL,
            item_name       VARCHAR(255),
            variant_name    VARCHAR(255) NOT NULL,
            description     TEXT,
            pricing_type    VARCHAR(20)  NOT NULL DEFAULT 'FIXED',
            default_width_ft  FLOAT,
            default_height_ft FLOAT,
            essential_price NUMERIC(12,2),
            standard_price  NUMERIC(12,2),
            premium_price   NUMERIC(12,2),
            luxury_price    NUMERIC(12,2),
            display_order   INTEGER,
            is_active       BOOLEAN NOT NULL DEFAULT TRUE,
            created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_catalog_room_item_variants_room_item_id "
        "ON catalog_room_item_variants (room_item_id)"
    )

    # ------------------------------------------------------------------
    # catalog_wizard_materials
    # ------------------------------------------------------------------
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS catalog_wizard_materials (
            id                        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            material_name             VARCHAR(255) NOT NULL,
            tier                      VARCHAR(20),
            description               TEXT,
            unit                      VARCHAR(20) NOT NULL DEFAULT 'sqft',
            price_adjustment_per_sqft NUMERIC(10,2) NOT NULL DEFAULT 0,
            is_base                   BOOLEAN NOT NULL DEFAULT FALSE,
            display_order             INTEGER,
            is_active                 BOOLEAN NOT NULL DEFAULT TRUE,
            created_at                TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at                TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )

    # ------------------------------------------------------------------
    # catalog_wizard_finishes
    # ------------------------------------------------------------------
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS catalog_wizard_finishes (
            id                        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            finish_name               VARCHAR(255) NOT NULL,
            description               TEXT,
            unit                      VARCHAR(20) NOT NULL DEFAULT 'sqft',
            price_adjustment_per_sqft NUMERIC(10,2) NOT NULL DEFAULT 0,
            is_base                   BOOLEAN NOT NULL DEFAULT FALSE,
            display_order             INTEGER,
            is_active                 BOOLEAN NOT NULL DEFAULT TRUE,
            created_at                TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at                TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )

    # ------------------------------------------------------------------
    # catalog_wizard_hardware
    # ------------------------------------------------------------------
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS catalog_wizard_hardware (
            id                       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            hardware_name            VARCHAR(255) NOT NULL,
            tier                     VARCHAR(20),
            description              TEXT,
            unit                     VARCHAR(20) NOT NULL DEFAULT 'item',
            price_adjustment_per_item NUMERIC(10,2) NOT NULL DEFAULT 0,
            is_base                  BOOLEAN NOT NULL DEFAULT FALSE,
            display_order            INTEGER,
            is_active                BOOLEAN NOT NULL DEFAULT TRUE,
            created_at               TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at               TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )

    # ------------------------------------------------------------------
    # Seed: catalog_wizard_materials (skip if already seeded)
    # ------------------------------------------------------------------
    op.execute(
        """
        INSERT INTO catalog_wizard_materials
            (id, material_name, tier, description, unit, price_adjustment_per_sqft,
             is_base, display_order, created_at, updated_at)
        SELECT gen_random_uuid(), v.material_name, v.tier, v.description,
               'sqft', v.adj, v.is_base, v.display_order, now(), now()
        FROM (VALUES
            ('Commercial plywood',  'essential', 'Cost-smart base for budget execution',       0,    TRUE,  1),
            ('MR plywood',          'standard',  'Moisture resistant — bedrooms, living rooms', 100,  FALSE, 2),
            ('HDHMR board',         'standard',  'High density, low expansion — clean cuts',   200,  FALSE, 3),
            ('BWP plywood',         'premium',   'Boiling-water-proof — kitchens, baths',      350,  FALSE, 4),
            ('Premium BWP plywood', 'luxury',    'Top-grade BWP, long life, premium core',     500,  FALSE, 5)
        ) AS v(material_name, tier, description, adj, is_base, display_order)
        WHERE NOT EXISTS (SELECT 1 FROM catalog_wizard_materials LIMIT 1)
        """
    )

    # ------------------------------------------------------------------
    # Seed: catalog_wizard_finishes (skip if already seeded)
    # ------------------------------------------------------------------
    op.execute(
        """
        INSERT INTO catalog_wizard_finishes
            (id, finish_name, description, unit, price_adjustment_per_sqft,
             is_base, display_order, created_at, updated_at)
        SELECT gen_random_uuid(), v.finish_name, v.description,
               'sqft', v.adj, v.is_base, v.display_order, now(), now()
        FROM (VALUES
            ('Basic laminate',       'Functional matte laminate',              -450, FALSE, 1),
            ('Branded 1mm laminate', 'Quality branded laminate',               -330, FALSE, 2),
            ('Premium laminate',     'Designer textures and gloss',            -230, FALSE, 3),
            ('Acrylic finish',       'Mirror-grade gloss, vivid colour',          0, TRUE,  4),
            ('PU finish',            'Spray-painted PU, premium soft sheen',    200, FALSE, 5),
            ('Veneer finish',        'Natural wood veneer',                     300, FALSE, 6),
            ('Glass profile finish', 'Aluminium profile with glass insert',     400, FALSE, 7),
            ('Fluted panel finish',  'Vertical fluted texture panels',         -100, FALSE, 8)
        ) AS v(finish_name, description, adj, is_base, display_order)
        WHERE NOT EXISTS (SELECT 1 FROM catalog_wizard_finishes LIMIT 1)
        """
    )

    # ------------------------------------------------------------------
    # Seed: catalog_wizard_hardware (skip if already seeded)
    # ------------------------------------------------------------------
    op.execute(
        """
        INSERT INTO catalog_wizard_hardware
            (id, hardware_name, tier, description, unit, price_adjustment_per_item,
             is_base, display_order, created_at, updated_at)
        SELECT gen_random_uuid(), v.hardware_name, v.tier, v.description,
               'item', v.adj, v.is_base, v.display_order, now(), now()
        FROM (VALUES
            ('Economy hardware',          'economy',    'Basic hinges and channels',     -35000, FALSE, 1),
            ('Standard branded hardware', 'standard',   'Ebco / Godrej grade',           -27000, FALSE, 2),
            ('Soft-close hardware',       'soft_close', 'Soft-close hinges and channels',-17000, FALSE, 3),
            ('Premium imported hardware', 'premium',    'Hettich / Hafele / Blum',            0, TRUE,  4)
        ) AS v(hardware_name, tier, description, adj, is_base, display_order)
        WHERE NOT EXISTS (SELECT 1 FROM catalog_wizard_hardware LIMIT 1)
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS catalog_wizard_hardware")
    op.execute("DROP TABLE IF EXISTS catalog_wizard_finishes")
    op.execute("DROP TABLE IF EXISTS catalog_wizard_materials")
    op.execute("DROP INDEX IF EXISTS ix_catalog_room_item_variants_room_item_id")
    op.execute("DROP TABLE IF EXISTS catalog_room_item_variants")
    op.execute("DROP INDEX IF EXISTS ix_catalog_room_items_room_ref_id")
    op.execute("DROP TABLE IF EXISTS catalog_room_items")
