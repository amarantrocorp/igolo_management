"""Drop all user-defined enum types and tables from public schema (dev reset)."""
import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
import asyncpg

load_dotenv()


async def cleanup():
    host = os.getenv("DB_HOST")
    port = int(os.getenv("DB_PORT", 5432))
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    database = os.getenv("DB_NAME", "postgres")

    print(f"Connecting to {host}:{port}/{database} as {user}...")
    conn = await asyncpg.connect(
        host=host, port=port, user=user, password=password,
        database=database, ssl="require",
    )

    # Drop all tables in public schema
    tables = await conn.fetch("""
        SELECT tablename FROM pg_tables
        WHERE schemaname = 'public'
          AND tablename != 'alembic_version'
    """)
    for t in tables:
        print(f"  Dropping table: {t['tablename']}")
        await conn.execute(f'DROP TABLE IF EXISTS "{t["tablename"]}" CASCADE')

    # Drop alembic_version last
    await conn.execute("DROP TABLE IF EXISTS alembic_version CASCADE")
    print("  Dropped alembic_version")

    # Drop all user-defined enum types
    types = await conn.fetch("""
        SELECT t.typname
        FROM pg_type t
        JOIN pg_namespace n ON t.typnamespace = n.oid
        WHERE n.nspname = 'public' AND t.typtype = 'e'
    """)
    for t in types:
        print(f"  Dropping enum: {t['typname']}")
        await conn.execute(f'DROP TYPE IF EXISTS "{t["typname"]}" CASCADE')

    await conn.close()
    print("\nDone — DB is clean. Now run: alembic upgrade head")


if __name__ == "__main__":
    asyncio.run(cleanup())
