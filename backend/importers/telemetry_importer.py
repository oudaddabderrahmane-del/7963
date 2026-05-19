import json
from datetime import datetime
from typing import Any, AsyncGenerator, Optional
from .base_importer import BaseImporter, ImportResult
import logging

logger = logging.getLogger(__name__)


class TelemetryImporter(BaseImporter):
    BATCH_SIZE = 1000
    REQUIRED_FIELDS = {"session_id", "lap_number", "timestamp"}
    OPTIONAL_FIELDS = {
        "speed", "rpm", "gear", "throttle", "brake",
        "steering_angle", "lateral_g", "longitudinal_g",
        "tire_temp_fl", "tire_temp_fr", "tire_temp_rl", "tire_temp_rr",
        "brake_temp_fl", "brake_temp_fr", "brake_temp_rl", "brake_temp_rr",
    }

    async def validate_row(self, row: dict) -> tuple[bool, Optional[str]]:
        missing = self.REQUIRED_FIELDS - set(row.keys())
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        try:
            lap = int(row["lap_number"])
            if lap < 1:
                return False, f"Invalid lap number: {lap}"
        except (ValueError, TypeError):
            return False, f"Invalid lap number: {row.get('lap_number')}"
        return True, None

    async def import_csv(self, file_content: str, session_id: Optional[int] = None, **kwargs) -> ImportResult:
        result = ImportResult()
        rows = self._parse_csv(file_content)
        result.total_rows = len(rows)
        start = datetime.now()
        batch = []

        for i, row in enumerate(rows):
            if session_id:
                row["session_id"] = session_id
            valid, err = await self.validate_row(row)
            if not valid:
                result.skipped += 1
                result.errors.append(f"Row {i}: {err}")
                continue

            try:
                point = self._build_telemetry_point(row)
                batch.append(point)
                result.imported += 1

                if len(batch) >= self.BATCH_SIZE:
                    self.db.add_all(batch)
                    await self.db.flush()
                    batch.clear()
            except Exception as e:
                result.skipped += 1
                result.errors.append(f"Row {i}: {str(e)}")

        if batch:
            self.db.add_all(batch)
            await self.db.flush()

        await self.db.commit()
        result.duration_ms = int((datetime.now() - start).total_seconds() * 1000)
        logger.info(f"Imported {result.imported}/{result.total_rows} telemetry points in {result.duration_ms}ms")
        return result

    async def import_json(self, file_content: str, **kwargs) -> ImportResult:
        result = ImportResult()
        items = self._parse_json(file_content)
        result.total_rows = len(items)
        start = datetime.now()
        batch = []

        for i, item in enumerate(items):
            valid, err = await self.validate_row(item)
            if not valid:
                result.skipped += 1
                result.errors.append(f"Item {i}: {err}")
                continue

            try:
                point = self._build_telemetry_point(item)
                batch.append(point)
                result.imported += 1

                if len(batch) >= self.BATCH_SIZE:
                    self.db.add_all(batch)
                    await self.db.flush()
                    batch.clear()
            except Exception as e:
                result.skipped += 1
                result.errors.append(f"Item {i}: {str(e)}")

        if batch:
            self.db.add_all(batch)
            await self.db.flush()

        await self.db.commit()
        result.duration_ms = int((datetime.now() - start).total_seconds() * 1000)
        return result

    async def stream_import(self, generator: AsyncGenerator[dict, None], **kwargs) -> ImportResult:
        result = ImportResult()
        start = datetime.now()
        batch = []

        async for row in generator:
            result.total_rows += 1
            valid, err = await self.validate_row(row)
            if not valid:
                result.skipped += 1
                result.errors.append(f"Row {result.total_rows}: {err}")
                continue

            try:
                point = self._build_telemetry_point(row)
                batch.append(point)
                result.imported += 1

                if len(batch) >= self.BATCH_SIZE:
                    self.db.add_all(batch)
                    await self.db.flush()
                    batch.clear()
            except Exception as e:
                result.skipped += 1
                result.errors.append(f"Row {result.total_rows}: {str(e)}")

        if batch:
            self.db.add_all(batch)
            await self.db.flush()

        await self.db.commit()
        result.duration_ms = int((datetime.now() - start).total_seconds() * 1000)
        return result

    def _build_telemetry_point(self, row: dict) -> Any:
        from backend.models import TelemetryData

        return TelemetryData(
            session_id=self._safe_int(row["session_id"]),
            lap_number=self._safe_int(row["lap_number"]),
            timestamp=self._safe_datetime(row.get("timestamp"), fmt="%Y-%m-%dT%H:%M:%S") or datetime.utcnow(),
            speed=self._safe_float(row.get("speed")),
            rpm=self._safe_float(row.get("rpm")),
            gear=self._safe_int(row.get("gear")),
            throttle=self._safe_float(row.get("throttle")),
            brake=self._safe_float(row.get("brake")),
            steering_angle=self._safe_float(row.get("steering_angle")),
            lateral_g=self._safe_float(row.get("lateral_g")),
            longitudinal_g=self._safe_float(row.get("longitudinal_g")),
            tire_temp_fl=self._safe_float(row.get("tire_temp_fl")),
            tire_temp_fr=self._safe_float(row.get("tire_temp_fr")),
            tire_temp_rl=self._safe_float(row.get("tire_temp_rl")),
            tire_temp_rr=self._safe_float(row.get("tire_temp_rr")),
            brake_temp_fl=self._safe_float(row.get("brake_temp_fl")),
            brake_temp_fr=self._safe_float(row.get("brake_temp_fr")),
            brake_temp_rl=self._safe_float(row.get("brake_temp_rl")),
            brake_temp_rr=self._safe_float(row.get("brake_temp_rr")),
            metadata={k: row[k] for k in row if k not in self.REQUIRED_FIELDS and k not in self.OPTIONAL_FIELDS},
        )
