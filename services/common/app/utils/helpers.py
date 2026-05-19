import uuid
import re
from datetime import datetime, timezone
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select


def generate_uuid() -> str:
    return str(uuid.uuid4())


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text.strip("-")


async def paginate(query: Select, page: int, page_size: int, session: AsyncSession):
    offset = (page - 1) * page_size
    count_q = query.with_only_columns(func.count(), order_by_from_query=False)
    total_result = await session.execute(count_q)
    total = total_result.scalar() or 0
    result = await session.execute(query.offset(offset).limit(page_size))
    items = result.scalars().all()
    pages = max(1, (total + page_size - 1) // page_size)
    return items, total, page, pages


def safe_float(val, default: float = 0.0) -> float:
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def safe_int(val, default: int = 0) -> int:
    if val is None:
        return default
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


def truncate(text: str, max_length: int = 100) -> str:
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."
