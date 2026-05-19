import asyncio
import logging
import time
from contextlib import asynccontextmanager
from typing import (Any, AsyncGenerator, Callable, Dict, List,
                    Optional, Tuple, Type, TypeVar)
from uuid import uuid4

from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         event, text, select, func, and_, or_)
from sqlalchemy.ext.asyncio import (AsyncSession, AsyncEngine,
                                     create_async_engine,
                                     async_sessionmaker)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.pool import QueuePool, NullPool
from sqlalchemy.dialects.postgresql import (UUID, ARRAY, JSONB,
                                             TSVECTOR, BIGINT,
                                             INET, CIDR)

from app.config import settings

logger = logging.getLogger("7963.database")

Base = declarative_base()
metadata = Base.metadata

T = TypeVar("T", bound=Base)


class DatabaseManager:
    def __init__(self):
        self._engine: Optional[AsyncEngine] = None
        self._session_factory: Optional[async_sessionmaker] = None
        self._stats = {
            "queries": 0,
            "connections_created": 0,
            "total_query_time_ms": 0.0,
            "avg_query_time_ms": 0.0,
        }

    async def initialize(self):
        self._engine = create_async_engine(
            settings.postgres_dsn,
            echo=settings.postgres_echo,
            pool_size=settings.postgres_pool_size,
            max_overflow=settings.postgres_max_overflow,
            pool_timeout=settings.postgres_pool_timeout,
            pool_recycle=settings.postgres_pool_recycle,
            pool_pre_ping=True,
            pool_use_lifo=True,
            json_serializer=lambda x: x,
            json_deserializer=lambda x: x,
            connect_args={
                "statement_timeout": settings.postgres_statement_timeout,
                "command_timeout": settings.postgres_statement_timeout // 1000,
            },
            execution_options={
                "isolation_level": "READ COMMITTED",
                "postgresql_readonly": False,
            },
        )

        self._session_factory = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        logger.info(
            f"PostgreSQL connected. Pool: {settings.postgres_pool_size}"
            f"/{settings.postgres_pool_size + settings.postgres_max_overflow}"
        )

    async def shutdown(self):
        if self._engine:
            await self._engine.dispose()
            logger.info("PostgreSQL connections closed")

    @property
    def session_factory(self) -> async_sessionmaker:
        if not self._session_factory:
            raise RuntimeError("Database not initialized")
        return self._session_factory

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        session = self.session_factory()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    @asynccontextmanager
    async def get_readonly_session(self) -> AsyncGenerator[AsyncSession, None]:
        async with self.get_session() as session:
            await session.execute(text("SET TRANSACTION READ ONLY"))
            yield session

    async def execute(self, stmt: Any,
                       params: Optional[Dict] = None,
                       session: Optional[AsyncSession] = None) -> Any:
        if session:
            result = await session.execute(stmt, params)
            return result

        async with self.get_session() as s:
            result = await s.execute(stmt, params)
            return result

    async def fetch_all(self, stmt: Any,
                         params: Optional[Dict] = None) -> List[Any]:
        start = time.time()
        async with self.get_session() as session:
            result = await session.execute(stmt, params)
            rows = result.fetchall()
            self._record_query(time.time() - start)
            return rows

    async def fetch_one(self, stmt: Any,
                         params: Optional[Dict] = None) -> Optional[Any]:
        start = time.time()
        async with self.get_session() as session:
            result = await session.execute(stmt, params)
            row = result.fetchone()
            self._record_query(time.time() - start)
            return row

    async def scalar(self, stmt: Any,
                      params: Optional[Dict] = None) -> Optional[Any]:
        start = time.time()
        async with self.get_session() as session:
            result = await session.execute(stmt, params)
            value = result.scalar()
            self._record_query(time.time() - start)
            return value

    async def bulk_insert(self, model_class: Type[Base],
                           records: List[Dict],
                           batch_size: int = 500,
                           returning: bool = False) -> int:
        inserted = 0
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            async with self.get_session() as session:
                try:
                    stmt = model_class.__table__.insert().values(batch)
                    if returning:
                        result = await session.execute(stmt.returning(
                            model_class.__table__.c.id
                        ))
                        inserted += len(result.fetchall())
                    else:
                        await session.execute(stmt)
                        inserted += len(batch)
                except Exception as e:
                    logger.error(f"Bulk insert error: {e}")
                    raise
        return inserted

    async def bulk_update(self, model_class: Type[Base],
                           records: List[Dict],
                           id_field: str = "id",
                           batch_size: int = 500):
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            async with self.get_session() as session:
                try:
                    for record in batch:
                        stmt = (
                            model_class.__table__.update()
                            .where(getattr(model_class, id_field) == record[id_field])
                            .values(**{k: v for k, v in record.items()
                                      if k != id_field})
                        )
                        await session.execute(stmt)
                except Exception as e:
                    logger.error(f"Bulk update error: {e}")
                    raise

    async def bulk_upsert(self, model_class: Type[Base],
                           records: List[Dict],
                           conflict_columns: List[str],
                           update_columns: Optional[List[str]] = None,
                           batch_size: int = 500):
        table = model_class.__table__
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            async with self.get_session() as session:
                try:
                    for record in batch:
                        stmt = (
                            table.insert()
                            .values(**record)
                        )
                        if update_columns:
                            update_dict = {
                                col: record[col]
                                for col in update_columns
                                if col in record
                            }
                        else:
                            update_dict = {
                                k: v for k, v in record.items()
                                if k not in conflict_columns
                            }
                        stmt = stmt.on_conflict_do_update(
                            index_elements=conflict_columns,
                            set_=update_dict,
                        )
                        await session.execute(stmt)
                except Exception as e:
                    logger.error(f"Bulk upsert error: {e}")
                    raise

    async def paginate(self, query: Any,
                        page: int = 1,
                        page_size: int = 20,
                        session: Optional[AsyncSession] = None) -> Dict:
        offset = (page - 1) * page_size
        async with self.get_session() as s:
            count_query = select(func.count()).select_from(query.subquery())
            total = await s.scalar(count_query)
            result = await s.execute(query.offset(offset).limit(page_size))
            items = result.fetchall()
            return {
                "items": items,
                "total": total or 0,
                "page": page,
                "page_size": page_size,
                "pages": -(-(total or 0) // page_size),
            }

    async def cursor_paginate(self, query: Any,
                               cursor_column: Any,
                               cursor: Optional[Any] = None,
                               limit: int = 20) -> Dict:
        if cursor:
            query = query.where(cursor_column > cursor)
        query = query.order_by(cursor_column).limit(limit + 1)
        async with self.get_session() as session:
            result = await session.execute(query)
            rows = result.fetchall()
            has_more = len(rows) > limit
            items = rows[:limit]
            next_cursor = getattr(items[-1][0], cursor_column.name, None) if items else None
            return {
                "items": items,
                "next_cursor": str(next_cursor) if next_cursor else None,
                "has_more": has_more,
            }

    async def connection_pool_stats(self) -> Dict:
        if not self._engine:
            return {}
        pool = self._engine.pool
        return {
            "size": pool.size(),
            "checked_in": pool.checkedin(),
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
        }

    def _record_query(self, elapsed: float):
        ms = elapsed * 1000
        self._stats["queries"] += 1
        self._stats["total_query_time_ms"] += ms
        self._stats["avg_query_time_ms"] = (
            self._stats["total_query_time_ms"] / self._stats["queries"]
        )

    async def get_stats(self) -> Dict:
        stats = {**self._stats}
        try:
            async with self.get_session() as session:
                result = await session.execute(
                    text("SELECT pg_database_size(current_database())")
                )
                db_size = result.scalar()
                stats["database_size_bytes"] = db_size

                result = await session.execute(text("""
                    SELECT count(*) FROM pg_stat_activity
                    WHERE state = 'active'
                """))
                stats["active_connections"] = result.scalar()

            stats["pool"] = await self.connection_pool_stats()
        except Exception as e:
            logger.error(f"DB stats error: {e}")
        return stats


db = DatabaseManager()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with db.get_session() as session:
        yield session


async def get_readonly_db() -> AsyncGenerator[AsyncSession, None]:
    async with db.get_readonly_session() as session:
        yield session


class PartitionHelper:
    @staticmethod
    async def create_partitioned_table(model_class: Type[Base],
                                        partition_column: str,
                                        partition_type: str = "RANGE",
                                        partition_interval: str = "monthly"):
        if partition_type.upper() == "RANGE":
            if partition_interval == "monthly":
                sql = f"""
                CREATE TABLE IF NOT EXISTS {model_class.__tablename__}_y2024m01
                PARTITION OF {model_class.__tablename__}
                FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
                """
                await db.execute(text(sql))

    @staticmethod
    async def ensure_time_partitions(table_name: str,
                                      partition_column: str,
                                      start_date: str = "2024-01-01",
                                      months_ahead: int = 12):
        from datetime import datetime, timedelta
        start = datetime.strptime(start_date, "%Y-%m-%d")
        for i in range(months_ahead):
            month_start = start + timedelta(days=30 * i)
            month_end = start + timedelta(days=30 * (i + 1))
            partition_name = (
                f"{table_name}_{month_start.year}_"
                f"{month_start.month:02d}"
            )
            sql = f"""
            CREATE TABLE IF NOT EXISTS {partition_name}
            PARTITION OF {table_name}
            FOR VALUES FROM ('{month_start.isoformat()}')
            TO ('{month_end.isoformat()}');
            """
            try:
                await db.execute(text(sql))
            except Exception:
                pass

    @staticmethod
    async def create_indexes_concurrently(model_class: Type[Base]):
        table = model_class.__table__
        for index in table.indexes:
            index_name = index.name or f"idx_{table.name}_{'_'.join(str(c) for c in index.columns)}"
            columns = ", ".join(str(c) for c in index.columns)
            unique = "UNIQUE" if index.unique else ""
            sql = f"""
            CREATE INDEX IF NOT EXISTS CONCURRENTLY {index_name}
            ON {table.name} {unique} ({columns});
            """
            try:
                await db.execute(text(sql))
            except Exception as e:
                logger.warning(f"Index creation error: {e}")


class QueryOptimizer:
    @staticmethod
    def hint_index(table: str, index_name: str) -> str:
        return f"/*+ Index({table} {index_name}) */"

    @staticmethod
    async def analyze_table(table_name: str):
        await db.execute(text(f"ANALYZE {table_name};"))

    @staticmethod
    async def get_query_plan(query: str, params: Optional[Dict] = None) -> str:
        result = await db.fetch_one(
            text(f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query}"),
            params
        )
        return result[0] if result else ""

    @staticmethod
    def optimize_ordering(query: Any, order_field: Any,
                           limit: int = 20) -> Any:
        return query.order_by(order_field.desc()).limit(limit)

    @staticmethod
    def add_parallel_hint(query: str, workers: int = 4) -> str:
        return f"/*+ Parallel({query} {workers}) */"


db_manager = DatabaseManager()
