import math
from typing import (Any, Callable, Dict, Generic, List,
                    Optional, TypeVar, Union)
from dataclasses import dataclass, field
from fastapi import Query

from app.config import settings


@dataclass
class PageParams:
    page: int = field(default=1)
    size: int = field(default=20)

    @classmethod
    def as_query(cls, page: int = Query(1, ge=1, description="Page number"),
                 size: int = Query(20, ge=1, le=settings.max_page_size,
                                   description="Items per page")):
        return cls(page=page, size=size)


@dataclass
class CursorParams:
    cursor: Optional[str] = field(default=None)
    limit: int = field(default=20)

    @classmethod
    def as_query(cls, cursor: Optional[str] = Query(None, description="Cursor for pagination"),
                 limit: int = Query(20, ge=1, le=settings.max_page_size,
                                    description="Items per page")):
        return cls(cursor=cursor, limit=limit)


@dataclass
class PaginatedResponse(Generic[dict]):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int = field(init=False)
    has_next: bool = field(init=False)
    has_prev: bool = field(init=False)

    def __post_init__(self):
        self.pages = max(1, math.ceil(self.total / self.size)) if self.total else 1
        self.has_next = self.page < self.pages
        self.has_prev = self.page > 1

    def to_dict(self) -> Dict:
        return {
            "items": self.items,
            "pagination": {
                "total": self.total,
                "page": self.page,
                "size": self.size,
                "pages": self.pages,
                "has_next": self.has_next,
                "has_prev": self.has_prev,
            },
        }


@dataclass
class CursorPaginatedResponse:
    items: List[Any]
    next_cursor: Optional[str]
    has_more: bool
    limit: int

    def to_dict(self) -> Dict:
        return {
            "items": self.items,
            "pagination": {
                "next_cursor": self.next_cursor,
                "has_more": self.has_more,
                "limit": self.limit,
            },
        }


def paginate(items: List[Any], total: int, params: PageParams) -> PaginatedResponse:
    return PaginatedResponse(
        items=items,
        total=total,
        page=params.page,
        size=params.size,
    )


def paginate_cursor(items: List[Any], limit: int,
                     has_more: bool,
                     next_cursor: Optional[str] = None) -> CursorPaginatedResponse:
    return CursorPaginatedResponse(
        items=items,
        next_cursor=next_cursor,
        has_more=has_more,
        limit=limit,
    )
