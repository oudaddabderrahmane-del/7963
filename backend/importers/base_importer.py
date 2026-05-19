import csv
import json
import io
from pathlib import Path
from typing import Any, AsyncGenerator, Optional
from datetime import datetime
import logging
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class ImportResult:
    def __init__(self):
        self.total_rows = 0
        self.imported = 0
        self.skipped = 0
        self.errors: list[str] = []
        self.duration_ms = 0

    @property
    def success_rate(self) -> float:
        if self.total_rows == 0:
            return 0.0
        return round(self.imported / self.total_rows * 100, 2)

    def to_dict(self) -> dict:
        return {
            "total_rows": self.total_rows,
            "imported": self.imported,
            "skipped": self.skipped,
            "errors": self.errors[:10],
            "success_rate": self.success_rate,
            "duration_ms": self.duration_ms,
        }


class BaseImporter:
    BATCH_SIZE = 500

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def import_csv(self, file_content: str, **kwargs) -> ImportResult:
        raise NotImplementedError

    async def import_json(self, file_content: str, **kwargs) -> ImportResult:
        raise NotImplementedError

    async def validate_row(self, row: dict) -> tuple[bool, Optional[str]]:
        return True, None

    def _parse_csv(self, content: str) -> list[dict]:
        reader = csv.DictReader(io.StringIO(content))
        return list(reader)

    def _parse_json(self, content: str) -> list[dict]:
        data = json.loads(content)
        if isinstance(data, dict):
            data = [data]
        return data

    def _safe_float(self, val: Any, default: float = 0.0) -> float:
        try:
            return float(val) if val is not None and str(val).strip() else default
        except (ValueError, TypeError):
            return default

    def _safe_int(self, val: Any, default: int = 0) -> int:
        try:
            return int(float(val)) if val is not None and str(val).strip() else default
        except (ValueError, TypeError):
            return default

    def _safe_str(self, val: Any, default: str = "") -> str:
        if val is None:
            return default
        return str(val).strip()

    def _safe_datetime(self, val: Any, fmt: str = "%Y-%m-%d", default: Optional[datetime] = None) -> Optional[datetime]:
        if not val:
            return default
        try:
            return datetime.strptime(str(val).strip(), fmt)
        except (ValueError, TypeError):
            return default
