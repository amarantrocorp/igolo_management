"""Create catalog_addons table and seed all 25 global add-ons.

Revision ID: z9a0b1c2d3e4
Revises: y8z9a0b1c2d3
Create Date: 2026-05-26

Global add-ons (not tied to a specific room item) from Smart_Quotation addOns.ts:
  Cabinet / storage:
   1.  Loft storage             sqft   ₹950  / ₹1150 / ₹1450 / ₹1850
   2.  Mirror shutter           sqft   ₹450  / ₹650  / ₹900  / ₹1300
   3.  Extra drawer             piece  ₹4500 / ₹6500 / ₹9500 / ₹14000
   4.  Lock                     piece  ₹1200 / ₹1500 / ₹2000 / ₹2500
   5.  Profile light            runft  ₹850  / ₹1200 / ₹1800 / ₹2800
   6.  Sensor light             piece  ₹1500 / ₹2200 / ₹3000 / ₹3500
   7.  Handleless profile       runft  ₹650  / ₹850  / ₹1200 / ₹1800
   8.  Soft-close upgrade       piece  ₹18000/ ₹18000/ ₹25000/ ₹35000
   9.  Extra shelf              piece  ₹1200 / ₹1500 / ₹2000 / ₹2500
  10.  Glass shutter            sqft   ₹600  / ₹850  / ₹1200 / ₹1800
  11.  Backlit mirror           piece  ₹8000 / ₹15000/ ₹28000/ ₹45000
  12.  CNC / Jaali panel        sqft   ₹650  / ₹950  / ₹1400 / ₹2200
  Electrical / lighting:
  13.  Light point              piece  ₹900  / ₹1300 / ₹1800 / ₹2500
  14.  Spot light supply+fixing piece  ₹650  / ₹1000 / ₹1600 / ₹2500
  15.  Strip light              runft  ₹450  / ₹650  / ₹950  / ₹1400
  16.  Fan point                piece  ₹1200 / ₹1600 / ₹2200 / ₹3000
  17.  Switchboard point        piece  ₹1800 / ₹2500 / ₹3500 / ₹5000
  Kitchen accessories:
  18.  Cutlery tray             piece  ₹5000 / ₹8000 / ₹12000/ ₹18000
  19.  Bottle pull-out          piece  ₹8000 / ₹14000/ ₹22000/ ₹35000
  20.  Tandem drawer            piece  ₹12000/ ₹20000/ ₹32000/ ₹48000
  21.  Corner unit              piece  ₹18000/ ₹30000/ ₹48000/ ₹75000
  22.  Tall unit                piece  ₹45000/ ₹70000/ ₹105000/₹160000
  23.  Pantry unit              piece  ₹38000/ ₹60000/ ₹95000/ ₹145000
  24.  Under-sink unit          piece  ₹10000/ ₹16000/ ₹28000/ ₹42000
  25.  Profile shutter upgrade  sqft   ₹450  / ₹650  / ₹950  / ₹1400
  26.  Quartz countertop upgrade sqft  ₹450  / ₹650  / ₹900  / ₹1200
"""

from alembic import op

revision = "z9a0b1c2d3e4"
down_revision = "y8z9a0b1c2d3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS catalog_addons (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            addon_id        TEXT        NOT NULL UNIQUE,
            label           TEXT        NOT NULL,
            kind            TEXT        NOT NULL DEFAULT 'piece',
            hint            TEXT,
            essential_price NUMERIC(12,2),
            standard_price  NUMERIC(12,2),
            premium_price   NUMERIC(12,2),
            luxury_price    NUMERIC(12,2),
            default_units   INTEGER,
            min_units       INTEGER,
            step            INTEGER     NOT NULL DEFAULT 1,
            display_order   INTEGER,
            is_active       BOOLEAN     NOT NULL DEFAULT TRUE,
            created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_catalog_addons_addon_id ON catalog_addons (addon_id)"
    )

    op.execute(
        """
        INSERT INTO catalog_addons
            (id, addon_id, label, kind, hint,
             essential_price, standard_price, premium_price, luxury_price,
             default_units, min_units, step, display_order, is_active, created_at, updated_at)
        VALUES
            -- Cabinet / storage add-ons
            (gen_random_uuid(), 'loft',               'Loft storage',               'sqft',  'Tier price / sq.ft',
              950,   1150,   1450,   1850,  20, 5, 1,  1, TRUE, now(), now()),
            (gen_random_uuid(), 'mirror-shutter',     'Mirror shutter',             'sqft',  'Tier price / sq.ft',
              450,    650,    900,   1300,  20, 4, 1,  2, TRUE, now(), now()),
            (gen_random_uuid(), 'extra-drawer',       'Extra drawer',               'piece', 'Tier price each',
             4500,   6500,   9500,  14000,   2, 1, 1,  3, TRUE, now(), now()),
            (gen_random_uuid(), 'lock',               'Lock',                       'piece', 'Tier price each',
             1200,   1500,   2000,   2500,   1, 1, 1,  4, TRUE, now(), now()),
            (gen_random_uuid(), 'profile-light',      'Profile light',              'runft', 'Tier price / running ft',
              850,   1200,   1800,   2800,  10, 2, 1,  5, TRUE, now(), now()),
            (gen_random_uuid(), 'sensor-light',       'Sensor light',               'piece', 'Tier price each',
             1500,   2200,   3000,   3500,   1, 1, 1,  6, TRUE, now(), now()),
            (gen_random_uuid(), 'handleless-profile', 'Handleless profile',         'runft', 'Tier price / running ft',
              650,    850,   1200,   1800,  10, 2, 1,  7, TRUE, now(), now()),
            (gen_random_uuid(), 'soft-close-upgrade', 'Soft-close upgrade',         'piece', 'Tier price per item/package',
            18000,  18000,  25000,  35000,   1, 1, 1,  8, TRUE, now(), now()),
            (gen_random_uuid(), 'extra-shelf',        'Extra shelf',                'piece', 'Tier price each',
             1200,   1500,   2000,   2500,   2, 1, 1,  9, TRUE, now(), now()),
            (gen_random_uuid(), 'glass-shutter',      'Glass shutter',              'sqft',  'Tier price / sq.ft',
              600,    850,   1200,   1800,  20, 4, 1, 10, TRUE, now(), now()),
            (gen_random_uuid(), 'backlit-mirror',     'Backlit mirror',             'piece', 'Tier price each',
             8000,  15000,  28000,  45000,   1, 1, 1, 11, TRUE, now(), now()),
            (gen_random_uuid(), 'cnc-jaali-panel',    'CNC / Jaali panel',          'sqft',  'Tier price / sq.ft',
              650,    950,   1400,   2200,  20, 4, 1, 12, TRUE, now(), now()),
            -- Electrical / lighting
            (gen_random_uuid(), 'basic-light-point',  'Light point',                'piece', 'Tier price each',
              900,   1300,   1800,   2500,   4, 1, 1, 13, TRUE, now(), now()),
            (gen_random_uuid(), 'premium-light-point','Spot light supply + fixing', 'piece', 'Tier price each',
              650,   1000,   1600,   2500,   2, 1, 1, 14, TRUE, now(), now()),
            (gen_random_uuid(), 'strip-light',        'Strip light',                'runft', 'Tier price / running ft',
              450,    650,    950,   1400,  10, 2, 1, 15, TRUE, now(), now()),
            (gen_random_uuid(), 'fan-point',          'Fan point',                  'piece', 'Tier price each',
             1200,   1600,   2200,   3000,   1, 1, 1, 16, TRUE, now(), now()),
            (gen_random_uuid(), 'switchboard-point',  'Switchboard point',          'piece', 'Tier price each',
             1800,   2500,   3500,   5000,   4, 1, 1, 17, TRUE, now(), now()),
            -- Kitchen accessories
            (gen_random_uuid(), 'cutlery-tray',       'Cutlery tray',               'piece', 'Tier price each',
             5000,   8000,  12000,  18000,   1, 1, 1, 18, TRUE, now(), now()),
            (gen_random_uuid(), 'bottle-pullout',     'Bottle pull-out',            'piece', 'Tier price each',
             8000,  14000,  22000,  35000,   1, 1, 1, 19, TRUE, now(), now()),
            (gen_random_uuid(), 'tandem-drawer',      'Tandem drawer',              'piece', 'Tier price each',
            12000,  20000,  32000,  48000,   2, 1, 1, 20, TRUE, now(), now()),
            (gen_random_uuid(), 'corner-unit',        'Corner unit',                'piece', 'Tier price each',
            18000,  30000,  48000,  75000,   1, 1, 1, 21, TRUE, now(), now()),
            (gen_random_uuid(), 'tall-unit',          'Tall unit',                  'piece', 'Tier price each',
            45000,  70000, 105000, 160000,   1, 1, 1, 22, TRUE, now(), now()),
            (gen_random_uuid(), 'pantry-unit',        'Pantry unit',                'piece', 'Tier price each',
            38000,  60000,  95000, 145000,   1, 1, 1, 23, TRUE, now(), now()),
            (gen_random_uuid(), 'under-sink-unit',    'Under-sink unit',            'piece', 'Tier price each',
            10000,  16000,  28000,  42000,   1, 1, 1, 24, TRUE, now(), now()),
            (gen_random_uuid(), 'profile-shutter',    'Profile shutter upgrade',    'sqft',  'Tier price / sq.ft',
              450,    650,    950,   1400,  30, 5, 1, 25, TRUE, now(), now()),
            (gen_random_uuid(), 'quartz-countertop',  'Quartz countertop upgrade',  'sqft',  'Indicative extra / sq.ft',
              450,    650,    900,   1200,  30, 5, 1, 26, TRUE, now(), now())
        ON CONFLICT (addon_id) DO NOTHING
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS catalog_addons")
