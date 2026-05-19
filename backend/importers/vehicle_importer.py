from datetime import datetime
from typing import Any, Optional
from .base_importer import BaseImporter, ImportResult
import logging

logger = logging.getLogger(__name__)


class VehicleImporter(BaseImporter):
    REQUIRED_FIELDS = {"name", "brand", "type", "year"}

    async def validate_row(self, row: dict) -> tuple[bool, Optional[str]]:
        missing = self.REQUIRED_FIELDS - set(row.keys())
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        try:
            year = int(row["year"])
            if year < 1900 or year > 2030:
                return False, f"Invalid year: {row['year']}"
        except (ValueError, TypeError):
            return False, f"Invalid year value: {row.get('year')}"
        return True, None

    async def import_csv(self, file_content: str, **kwargs) -> ImportResult:
        result = ImportResult()
        rows = self._parse_csv(file_content)
        result.total_rows = len(rows)
        start = datetime.now()
        batch = []

        for i, row in enumerate(rows):
            valid, err = await self.validate_row(row)
            if not valid:
                result.skipped += 1
                result.errors.append(f"Row {i}: {err}")
                continue

            try:
                vehicle = self._build_vehicle(row)
                batch.append(vehicle)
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
                vehicle = self._build_vehicle(item)
                batch.append(vehicle)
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

    def _build_vehicle(self, row: dict) -> Any:
        from backend.models import CarModel

        specs = {
            "engine": self._safe_str(row.get("engine")),
            "power_hp": self._safe_float(row.get("power_hp")),
            "torque_nm": self._safe_float(row.get("torque_nm")),
            "weight_kg": self._safe_float(row.get("weight_kg")),
            "top_speed": self._safe_float(row.get("top_speed")),
            "acceleration_0_100": self._safe_float(row.get("acceleration_0_100")),
            "drivetrain": self._safe_str(row.get("drivetrain")),
            "transmission": self._safe_str(row.get("transmission")),
            "fuel_type": self._safe_str(row.get("fuel_type")),
            "displacement_cc": self._safe_float(row.get("displacement_cc")),
        }
        specs = {k: v for k, v in specs.items() if v}

        return CarModel(
            name=self._safe_str(row["name"]),
            brand=self._safe_str(row["brand"]),
            type=self._safe_str(row["type"]),
            year=self._safe_int(row["year"]),
            category=self._safe_str(row.get("category", "")),
            description=self._safe_str(row.get("description")),
            image_url=self._safe_str(row.get("image_url")),
            specs=specs,
            is_featured=bool(row.get("is_featured", False)),
        )
