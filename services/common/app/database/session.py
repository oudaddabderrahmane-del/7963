from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from common_pkg.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)

async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db():
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    from common_pkg.database.base import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
