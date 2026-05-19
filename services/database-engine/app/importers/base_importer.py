import uuid
from datetime import datetime
from typing import Any
import httpx
import asyncio


class BaseImporter:
    def __init__(self, config, pickle_service, dedup_service, slug_service):
        self.config = config
        self.pickle_service = pickle_service
        self.dedup_service = dedup_service
        self.slug_service = slug_service

    def fetch_data(self, source: str, params: dict) -> list[dict]:
        for attempt in range(3):
            try:
                resp = httpx.get(source, params=params, timeout=30.0)
                resp.raise_for_status()
                data = resp.json()
                return self.parse_response(data)
            except Exception:
                if attempt == 2:
                    raise
                asyncio.sleep(2 ** attempt)
        return []

    def parse_response(self, response: dict) -> list[dict]:
        return response.get("data", response.get("results", []))

    def clean_record(self, record: dict) -> dict:
        cleaned = {}
        for k, v in record.items():
            if isinstance(v, str):
                v = v.strip()
                if v.lower() in ("null", "none", "", "n/a"):
                    v = None
            if v is not None:
                try:
                    if k in ("year", "hp", "torque_nm", "top_speed_kmh", "weight_kg", "msrp_usd", "zero_to_hundred"):
                        v = float(v) if "." in str(v) else int(v)
                except (ValueError, TypeError):
                    pass
            cleaned[k] = v
        return cleaned

    def normalize(self, records: list[dict]) -> list[dict]:
        result = []
        for rec in records:
            rec = self.clean_record(rec)
            if not rec.get("slug") and rec.get("name"):
                rec["slug"] = self.slug_service.generate(rec["name"])
            if not rec.get("search_text"):
                name = rec.get("name", "")
                company = rec.get("company", "")
                category = rec.get("category", "")
                hp = rec.get("hp", "")
                rec["search_text"] = f"{name} {company} {category} {hp}".strip()
            if not rec.get("tags"):
                rec["tags"] = []
            if not rec.get("created_at"):
                rec["created_at"] = datetime.utcnow().isoformat()
            result.append(rec)
        return result

    def validate(self, record: dict) -> bool:
        required = {"name", "company", "year"}
        if not required.issubset(record.keys()):
            return False
        if not record.get("name"):
            return False
        if not isinstance(record.get("year"), (int, float)):
            return False
        return True

    def deduplicate(self, records: list[dict]) -> list[dict]:
        return self.dedup_service.deduplicate(records)

    def save_as_pickle(self, data: list[dict], name: str):
        self.pickle_service.save(name, data)

    def load_from_pickle(self, name: str) -> list[dict]:
        return self.pickle_service.load(name)

    def get_landing_data(self) -> list[dict]:
        raise NotImplementedError
