import json
import logging
from typing import Optional
import httpx
from app.config import settings

logger = logging.getLogger(__name__)


class SearchService:
    def __init__(self):
        self.es_url = settings.ELASTICSEARCH_URL
        self.enabled = settings.ELASTICSEARCH_ENABLED
        self.client = httpx.AsyncClient(timeout=10.0) if self.enabled else None

    async def search(self, query: str, page: int = 1, page_size: int = 10) -> Optional[dict]:
        if not self.enabled or not self.client:
            return None

        try:
            from_index = (page - 1) * page_size
            es_query = {
                "from": from_index,
                "size": page_size,
                "query": {
                    "multi_match": {
                        "query": query,
                        "fields": [
                            "model_name^3",
                            "name^2",
                            "description",
                            "trim",
                            "company_name",
                        ],
                        "type": "best_fields",
                        "fuzziness": "AUTO",
                    }
                },
                "indices_boost": [{"vehicle_models": 3}, {"companies": 2}, {"tracks": 1}],
            }

            resp = await self.client.post(
                f"{self.es_url}/_search",
                json={"index": ["vehicle_models", "companies", "tracks"], **es_query},
            )
            if resp.status_code != 200:
                return None

            body = resp.json()
            hits = body.get("hits", {}).get("hits", [])
            results = {"companies": [], "models": [], "tracks": []}

            for hit in hits:
                src = hit["_source"]
                index = hit["_index"]
                if "companies" in index:
                    results["companies"].append(src)
                elif "vehicle_models" in index or "models" in index:
                    results["models"].append(src)
                elif "tracks" in index:
                    results["tracks"].append(src)

            return results

        except Exception as e:
            logger.warning(f"ES search failed: {e}")
            return None

    async def index_company(self, company: dict):
        if not self.enabled:
            return
        try:
            await self.client.post(f"{self.es_url}/companies/_doc/{company['id']}", json=company)
        except Exception as e:
            logger.warning(f"ES index company failed: {e}")

    async def index_model(self, model: dict):
        if not self.enabled:
            return
        try:
            await self.client.post(f"{self.es_url}/vehicle_models/_doc/{model['id']}", json=model)
        except Exception as e:
            logger.warning(f"ES index model failed: {e}")

    async def index_track(self, track: dict):
        if not self.enabled:
            return
        try:
            await self.client.post(f"{self.es_url}/tracks/_doc/{track['id']}", json=track)
        except Exception as e:
            logger.warning(f"ES index track failed: {e}")

    async def bulk_index(self, index: str, documents: list[dict]):
        if not self.enabled:
            return
        try:
            lines = []
            for doc in documents:
                action = json.dumps({"index": {"_index": index, "_id": doc["id"]}})
                lines.append(action)
                lines.append(json.dumps(doc))
            body = "\n".join(lines) + "\n"
            resp = await self.client.post(f"{self.es_url}/_bulk", content=body, headers={"Content-Type": "application/x-ndjson"})
            if resp.status_code != 200:
                logger.warning(f"Bulk index failed: {resp.status_code}")
        except Exception as e:
            logger.warning(f"Bulk index failed: {e}")

    async def autocomplete_es(self, prefix: str, limit: int = 8) -> Optional[dict]:
        if not self.enabled:
            return None
        try:
            es_query = {
                "size": 0,
                "query": {"prefix": {"model_name": {"value": prefix.lower()}}},
                "aggs": {
                    "models": {
                        "terms": {"field": "model_name.keyword", "size": limit, "order": {"_count": "desc"}}
                    }
                },
            }
            resp = await self.client.post(f"{self.es_url}/vehicle_models/_search", json=es_query)
            if resp.status_code != 200:
                return None
            buckets = resp.json().get("aggregations", {}).get("models", {}).get("buckets", [])
            return {"models": [b["key"] for b in buckets]}
        except Exception as e:
            logger.warning(f"ES autocomplete failed: {e}")
            return None
