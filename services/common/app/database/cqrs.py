from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from common_pkg.app.config import get_settings

settings = get_settings()

write_engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,
)

read_url = getattr(settings, "DATABASE_READ_URL", settings.DATABASE_URL)
read_engine = create_async_engine(
    read_url,
    pool_size=50,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,
)

WriteSession = async_sessionmaker(write_engine, expire_on_commit=False)
ReadSession = async_sessionmaker(read_engine, expire_on_commit=False)


async def get_write_db():
    async with WriteSession() as session:
        yield session


async def get_read_db():
    async with ReadSession() as session:
        yield session
