import uuid
from datetime import datetime


def generate_uuid() -> str:
    return str(uuid.uuid4())


def paginate(query, page: int = 1, page_size: int = 20):
    offset = (page - 1) * page_size
    return query.offset(offset).limit(page_size)


def now_utc() -> datetime:
    return datetime.utcnow()


def safe_float(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default
