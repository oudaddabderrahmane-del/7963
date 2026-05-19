import orjson
import msgpack
import pickle
from typing import Any, Dict, Optional
from datetime import datetime, date
from uuid import UUID


def orjson_default(obj: Any) -> str:
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, UUID):
        return str(obj)
    if hasattr(obj, "__dict__"):
        return obj.__dict__
    raise TypeError(f"Type {type(obj)} not serializable")


def serialize_orjson(data: Any) -> bytes:
    return orjson.dumps(data, default=orjson_default)


def deserialize_orjson(data: bytes) -> Any:
    return orjson.loads(data)


def serialize_msgpack(data: Any) -> bytes:
    return msgpack.dumps(data, default=orjson_default)


def deserialize_msgpack(data: bytes) -> Any:
    return msgpack.loads(data)


def serialize_pickle(data: Any) -> bytes:
    return pickle.dumps(data, protocol=pickle.HIGHEST_PROTOCOL)


def deserialize_pickle(data: bytes) -> Any:
    return pickle.loads(data)


def serialize_row(row: Any) -> Dict:
    if hasattr(row, "_mapping"):
        row = dict(row._mapping)
    elif hasattr(row, "__dict__"):
        row = row.__dict__
    elif isinstance(row, (list, tuple)):
        return [serialize_row(r) for r in row]

    if isinstance(row, dict):
        result = {}
        for key, value in row.items():
            if isinstance(key, str) and key.startswith("_"):
                continue
            if isinstance(value, (datetime, date)):
                result[key] = value.isoformat()
            elif isinstance(value, UUID):
                result[key] = str(value)
            elif isinstance(value, bytes):
                result[key] = value.hex()
            elif hasattr(value, "__dict__"):
                result[key] = serialize_row(value)
            else:
                result[key] = value
        return result
    return row


def serialize_rows(rows: list) -> list:
    return [serialize_row(r) for r in rows]


def serialize_paginated(items: list, total: int, page: int,
                         size: int) -> Dict:
    pages = max(1, (total + size - 1) // size) if total else 1
    return {
        "items": items,
        "pagination": {
            "total": total,
            "page": page,
            "size": size,
            "pages": pages,
            "has_next": page < pages,
            "has_prev": page > 1,
        },
    }
