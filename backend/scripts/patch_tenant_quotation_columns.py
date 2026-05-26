"""
One-shot script: add wizard columns to quotations table in every tenant schema.

Columns added (if not already present):
  - package_type    VARCHAR(50)
  - property_type   VARCHAR(50)
  - flat_size_sqft  FLOAT
  - city            VARCHAR(100)
  - budget_range    VARCHAR(50)
  - floor_plan_url  VARCHAR(500)
  - wizard_state    JSONB

Usage:
    cd backend
    source .venv/bin/activate
    python scripts/patch_tenant_quotation_columns.py
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

COLUMNS = [
    ("package_type",   "VARCHAR(50)"),
    ("property_type",  "VARCHAR(50)"),
    ("flat_size_sqft", "FLOAT"),
    ("city",           "VARCHAR(100)"),
    ("budget_range",   "VARCHAR(50)"),
    ("floor_plan_url", "VARCHAR(500)"),
    ("wizard_state",   "JSONB"),
]


async def patch():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Collect all tenant schema names from the public organizations table
        result = await session.execute(
            text("SELECT id, schema_name FROM public.organizations WHERE schema_name IS NOT NULL")
        )
        orgs = result.fetchall()

    if not orgs:
        print("No organizations with schema_name found.")
        await engine.dispose()
        return

    for org_id, schema in orgs:
        print(f"\n→ Patching schema: {schema!r}  (org {org_id})")
        for col_name, col_type in COLUMNS:
            # Each column gets its own connection/transaction so a failure
            # on one column doesn't abort subsequent ones.
            try:
                async with engine.begin() as conn:
                    await conn.execute(
                        text(
                            f'ALTER TABLE "{schema}".quotations '
                            f'ADD COLUMN IF NOT EXISTS {col_name} {col_type}'
                        )
                    )
                print(f"   ✓ {col_name}")
            except Exception as e:
                short = str(e).split("\n")[0]
                print(f"   ✗ {col_name}: {short}")

    await engine.dispose()
    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(patch())
