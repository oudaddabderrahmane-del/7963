"""
Database connection and session management.
"""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from .config import settings
import logging

logger = logging.getLogger(__name__)

USE_SQLITE = (os.environ.get("USE_SQLITE", "false").lower() == "true")
if USE_SQLITE:
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "7963_dev.db")
    db_url = f"sqlite+aiosqlite:///{db_path}"
    logger.info(f"Using SQLite database: {db_path}")
else:
    db_url = settings.DATABASE_URL
    logger.info(f"Using database: {db_url.split('@')[-1] if '@' in db_url else db_url}")

engine_kwargs = dict(echo=settings.DATABASE_ECHO)
if not USE_SQLITE:
    engine_kwargs.update(pool_pre_ping=True, pool_size=20, max_overflow=0)

engine = create_async_engine(db_url, **engine_kwargs)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for models
Base = declarative_base()


async def get_db() -> AsyncSession:
    """Dependency to get database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database session error: {str(e)}")
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """Close database connection."""
    await engine.dispose()
