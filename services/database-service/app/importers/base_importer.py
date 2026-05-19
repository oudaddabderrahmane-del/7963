import abc
import logging
import hashlib
import re
from datetime import datetime, timezone
from dataclasses import dataclass, field
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import async_session_maker

logger = logging.getLogger("import_engine")


@dataclass
class ImportResult:
    imported: int = 0
    updated: int = 0
    skipped: int = 0
    failed: int = 0
    errors: list[str] = field(default_factory=list)

    def merge(self, other: "ImportResult") -> "ImportResult":
        self.imported += other.imported
        self.updated += other.updated
        self.skipped += other.skipped
        self.failed += other.failed
        self.errors.extend(other.errors)
        return self


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")


def fingerprint(data: dict) -> str:
    raw = "|".join(str(v) for v in sorted(data.items()) if v[1] is not None)
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


class BaseImporter(abc.ABC):
    source: str = "generic"
    batch_size: int = 500

    def __init__(self, session: AsyncSession | None = None):
        self._session = session

    async def get_session(self) -> AsyncSession:
        if self._session is None:
            async with async_session_maker() as s:
                return s
        return self._session

    # ─── Pipeline stages ────────────────────────────────────────

    @abc.abstractmethod
    async def fetch(self, **kwargs) -> list[dict]:
        ...

    def clean(self, raw: dict) -> dict:
        cleaned = {}
        for k, v in raw.items():
            if isinstance(v, str):
                v = v.strip()
                if not v:
                    v = None
            elif isinstance(v, float) and v != v:
                v = None
            cleaned[k] = v
        return cleaned

    def normalize(self, raw: dict) -> dict | None:
        return self.clean(raw)

    def validate(self, item: dict) -> bool:
        return bool(item.get("name") or item.get("model_name"))

    @abc.abstractmethod
    async def find_existing(self, item: dict, session: AsyncSession) -> Any | None:
        ...

    @abc.abstractmethod
    async def save(self, item: dict, session: AsyncSession) -> Any:
        ...

    @abc.abstractmethod
    async def update(self, existing: Any, item: dict, session: AsyncSession) -> Any:
        ...

    def add_import_tracking(self, item: dict) -> dict:
        item.setdefault("import_source", self.source)
        item.setdefault("import_id", fingerprint(item))
        item["last_synced_at"] = datetime.now(timezone.utc).isoformat()
        return item

    # ─── Orchestration ──────────────────────────────────────────

    async def run(self, **kwargs) -> ImportResult:
        result = ImportResult()
        try:
            raw_items = await self.fetch(**kwargs)
        except Exception as e:
            logger.exception("Fetch failed for %s: %s", self.source, e)
            result.errors.append(f"Fetch: {e}")
            result.failed = 1
            return result

        if not raw_items:
            logger.warning("No data fetched from %s", self.source)
            return result

        logger.info("Fetched %d raw items from %s", len(raw_items), self.source)

        for i, item in enumerate(raw_items):
            try:
                normalized = self.normalize(item)
                if normalized is None:
                    result.skipped += 1
                    continue
                if not self.validate(normalized):
                    result.skipped += 1
                    continue

                normalized = self.add_import_tracking(normalized)
                existing = await self.find_existing(normalized, await self.get_session())

                if existing:
                    merged = {**existing}
                    merged.update(normalized)
                    await self.update(existing, merged, await self.get_session())
                    result.updated += 1
                else:
                    await self.save(normalized, await self.get_session())
                    result.imported += 1

            except Exception as e:
                logger.exception("Item %d failed in %s: %s", i, self.source, e)
                result.failed += 1
                result.errors.append(f"Item {i}: {e}")

            if (i + 1) % self.batch_size == 0:
                logger.info("Processed %d/%d items from %s", i + 1, len(raw_items), self.source)

        logger.info(
            "Import %s complete: +%d imported, %d updated, %d skipped, %d failed",
            self.source, result.imported, result.updated, result.skipped, result.failed,
        )
        return result
