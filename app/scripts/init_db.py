import os, asyncio
from functools import lru_cache
from typing import Tuple
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from sqlalchemy import text
from dotenv import load_dotenv

from app.infrastructure.database.orm.base import Base
# Import models so they register into Base.metadata
from app.infrastructure.database.orm import report_orm, image_orm, classification_result_orm, incident_status_orm, incident_type_orm, inference_model_orm, inference_model_type_orm, label_model_orm, telegram_user_orm  # noqa: F401

load_dotenv()

def _build_db_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    user = os.getenv("DB_USER", "root")
    pwd = os.getenv("DB_PASSWORD", "password")
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "report_service")
    return f"mysql+aiomysql://{user}:{pwd}@{host}:{port}/{name}"

@lru_cache(maxsize=1)
def get_engine_urls() -> Tuple[str, str, str]:
    """
    Returns (server_url, db_name, full_url)
    - server_url: connection string without trailing database name
    - db_name: database name parsed from URL (without query string)
    - full_url: full database connection string
    """
    full_url = _build_db_url()
    prefix, tail = full_url.rsplit("/", 1)
    # Strip query string if present when extracting db name
    db_name = tail.split("?", 1)[0]
    server_url = prefix + "/"
    return server_url, db_name, full_url

@lru_cache(maxsize=1)
def get_server_engine() -> AsyncEngine:
    server_url, _, _ = get_engine_urls()
    return create_async_engine(server_url, future=True)

@lru_cache(maxsize=1)
def get_db_engine() -> AsyncEngine:
    _, _, full_url = get_engine_urls()
    return create_async_engine(full_url, future=True)

async def ensure_database_exists() -> None:
    server_engine: AsyncEngine = get_server_engine()
    _, db_name, _ = get_engine_urls()
    async with server_engine.begin() as conn:
        await conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )

async def ensure_tables_exist() -> None:
    db_engine: AsyncEngine = get_db_engine()
    async with db_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Attempt simple column adjustments (non-destructive) for existing tables
    # NOTE: For production use, apply a proper migration tool like Alembic.
    await _apply_simple_schema_upgrades()

async def _apply_simple_schema_upgrades() -> None:
    """Apply lightweight, idempotent schema tweaks without full migrations.
    Currently ensures telegram_user.chat_id is BIGINT.
    """
    from sqlalchemy import text
    db_engine: AsyncEngine = get_db_engine()
    async with db_engine.begin() as conn:
        try:
            # MySQL only: modify column type if smaller than BIGINT
            await conn.execute(text(
                "ALTER TABLE telegram_user MODIFY COLUMN chat_id BIGINT"
            ))
        except Exception:
            # Silently ignore (e.g., permission issues or DB other than MySQL)
            pass
        try:
            # Ensure a unique index on chat_id to prevent duplicates and make upserts reliable
            await conn.execute(text(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_telegram_user_chat_id ON telegram_user (chat_id)"
            ))
        except Exception:
            # Older MySQL versions may not support IF NOT EXISTS for indexes; try a fallback
            try:
                await conn.execute(text(
                    "ALTER TABLE telegram_user ADD UNIQUE INDEX uq_telegram_user_chat_id (chat_id)"
                ))
            except Exception:
                pass

async def dispose_engines() -> None:
    """Dispose singleton async engines to release connections before loop closes."""
    try:
        eng = get_server_engine()
        await eng.dispose()
    except Exception:
        pass
    try:
        eng = get_db_engine()
        await eng.dispose()
    except Exception:
        pass

async def seed_initial_data() -> None:
    """Seed catalog tables with initial data"""
    from app.scripts.seed_data import main as seed_main
    await seed_main()

async def main():
    print("Initializing database...")
    await ensure_database_exists()
    print("✓ Database ensured")
    await ensure_tables_exist()
    print("✓ Tables ensured")
    await seed_initial_data()
    print("✓ Database initialization complete!")

if __name__ == "__main__":
    asyncio.run(main())