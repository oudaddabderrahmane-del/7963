import logging
from typing import Any
from elasticsearch import AsyncElasticsearch, helpers
from sqlalchemy import select
from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Company, VehicleModel, Track
from app.config import settings

logger = logging.getLogger("search_indexer")


COMPANY_MAPPING = {
    "properties": {
        "name": {"type": "text", "analyzer": "standard", "fields": {"keyword": {"type": "keyword"}}},
        "slug": {"type": "keyword"},
        "legal_name": {"type": "text"},
        "description": {"type": "text"},
        "country": {"type": "keyword"},
        "category": {"type": "keyword"},
        "subcategory": {"type": "keyword"},
        "founded_year": {"type": "integer"},
        "suggest": {"type": "completion"},
    }
}

MODEL_MAPPING = {
    "properties": {
        "model_name": {"type": "text", "analyzer": "standard", "fields": {"keyword": {"type": "keyword"}}},
        "company_name": {"type": "text"},
        "company_id": {"type": "keyword"},
        "generation": {"type": "keyword"},
        "trim": {"type": "text"},
        "category": {"type": "keyword"},
        "subcategory": {"type": "keyword"},
        "body_type": {"type": "keyword"},
        "engine_type": {"type": "keyword"},
        "fuel_type": {"type": "keyword"},
        "horsepower": {"type": "integer"},
        "year_start": {"type": "integer"},
        "year_end": {"type": "integer"},
        "transmission": {"type": "keyword"},
        "drive_type": {"type": "keyword"},
        "top_speed_kmh": {"type": "integer"},
        "suggest": {"type": "completion"},
    }
}

TRACK_MAPPING = {
    "properties": {
        "name": {"type": "text", "analyzer": "standard", "fields": {"keyword": {"type": "keyword"}}},
        "slug": {"type": "keyword"},
        "country": {"type": "keyword"},
        "city": {"type": "text"},
        "track_type": {"type": "keyword"},
        "length_km": {"type": "float"},
        "turns": {"type": "integer"},
        "difficulty_score": {"type": "integer"},
        "suggest": {"type": "completion"},
    }
}


class SearchIndexer:
    def __init__(self):
        self._client: AsyncElasticsearch | None = None
        self._enabled = settings.ELASTICSEARCH_ENABLED

    async def get_client(self) -> AsyncElasticsearch | None:
        if not self._enabled:
            return None
        if self._client is None:
            try:
                self._client = AsyncElasticsearch(
                    settings.ELASTICSEARCH_URL,
                    request_timeout=30,
                    max_retries=3,
                    retry_on_timeout=True,
                )
                if not await self._client.ping():
                    logger.warning("Elasticsearch ping failed, search indexing disabled")
                    self._enabled = False
                    self._client = None
                    return None
            except Exception as e:
                logger.warning("Elasticsearch connection failed: %s", e)
                self._enabled = False
                return None
        return self._client

    async def ensure_index(self, index: str, mapping: dict) -> None:
        client = await self.get_client()
        if not client:
            return
        try:
            exists = await client.indices.exists(index=index)
            if not exists:
                await client.indices.create(
                    index=index,
                    body={
                        "settings": {
                            "number_of_shards": 1,
                            "number_of_replicas": 0,
                            "analysis": {
                                "analyzer": {
                                    "autocomplete": {
                                        "tokenizer": "standard",
                                        "filter": ["lowercase", "edge_ngram"],
                                    }
                                }
                            },
                            "filter": {
                                "edge_ngram": {
                                    "type": "edge_ngram",
                                    "min_gram": 2,
                                    "max_gram": 20,
                                }
                            }
                        },
                        "mappings": mapping,
                    },
                )
                logger.info("Created ES index: %s", index)
        except Exception as e:
            logger.error("Failed to create index %s: %s", index, e)

    async def index_companies(self, companies: list[dict]) -> int:
        client = await self.get_client()
        if not client:
            return 0
        await self.ensure_index("companies", COMPANY_MAPPING)
        actions = [
            {
                "_index": "companies",
                "_id": c["id"],
                "_source": {
                    "name": c.get("name"),
                    "slug": c.get("slug"),
                    "legal_name": c.get("legal_name"),
                    "description": c.get("description"),
                    "country": c.get("country"),
                    "category": c.get("category"),
                    "subcategory": c.get("subcategory"),
                    "founded_year": c.get("founded_year"),
                    "suggest": {"input": [c.get("name", ""), c.get("legal_name", "")]},
                },
            }
            for c in companies if c.get("is_active", True)
        ]
        if not actions:
            return 0
        success, errors = await helpers.async_bulk(client, actions, chunk_size=500)
        if errors:
            logger.warning("ES bulk index errors for companies: %s", errors[:5])
        return success

    async def index_models(self, models: list[dict]) -> int:
        client = await self.get_client()
        if not client:
            return 0
        await self.ensure_index("vehicle_models", MODEL_MAPPING)
        actions = [
            {
                "_index": "vehicle_models",
                "_id": m["id"],
                "_source": {
                    "model_name": m.get("model_name"),
                    "company_name": m.get("company_name", ""),
                    "company_id": m.get("company_id"),
                    "generation": m.get("generation"),
                    "trim": m.get("trim"),
                    "category": m.get("category"),
                    "subcategory": m.get("subcategory"),
                    "body_type": m.get("body_type"),
                    "engine_type": m.get("engine_type"),
                    "fuel_type": m.get("fuel_type"),
                    "horsepower": m.get("horsepower"),
                    "year_start": m.get("year_start"),
                    "year_end": m.get("year_end"),
                    "transmission": m.get("transmission"),
                    "drive_type": m.get("drive_type"),
                    "top_speed_kmh": m.get("top_speed_kmh"),
                    "suggest": {"input": [m.get("model_name", "")] + [m.get("trim", "")]},
                },
            }
            for m in models if m.get("is_active", True)
        ]
        if not actions:
            return 0
        success, errors = await helpers.async_bulk(client, actions, chunk_size=500)
        if errors:
            logger.warning("ES bulk index errors for models: %s", errors[:5])
        return success

    async def index_tracks(self, tracks: list[dict]) -> int:
        client = await self.get_client()
        if not client:
            return 0
        await self.ensure_index("tracks", TRACK_MAPPING)
        actions = [
            {
                "_index": "tracks",
                "_id": t["id"],
                "_source": {
                    "name": t.get("name"),
                    "slug": t.get("slug"),
                    "country": t.get("country"),
                    "city": t.get("city"),
                    "track_type": t.get("track_type"),
                    "length_km": t.get("length_km"),
                    "turns": t.get("turns"),
                    "difficulty_score": t.get("difficulty_score"),
                    "suggest": {"input": [t.get("name", ""), t.get("city", "")]},
                },
            }
            for t in tracks if t.get("is_active", True)
        ]
        if not actions:
            return 0
        success, errors = await helpers.async_bulk(client, actions, chunk_size=500)
        if errors:
            logger.warning("ES bulk index errors for tracks: %s", errors[:5])
        return success

    async def reindex_all(self) -> dict:
        logger.info("Starting full reindex...")
        async with async_session_maker() as session:
            companies = (await session.execute(
                select(Company).where(Company.is_active == True)
            )).scalars().all()
            company_dicts = [c.to_dict() for c in companies]

            models = (await session.execute(
                select(VehicleModel).where(VehicleModel.is_active == True)
            )).scalars().all()
            model_map = {m.id: m for m in models}
            company_map = {c.id: c for c in companies}
            model_dicts = []
            for m in models:
                d = m.to_dict()
                if m.company_id and m.company_id in company_map:
                    d["company_name"] = company_map[m.company_id].name
                model_dicts.append(d)

            tracks = (await session.execute(
                select(Track).where(Track.is_active == True)
            )).scalars().all()
            track_dicts = [t.to_dict() for t in tracks]

        co_count = await self.index_companies(company_dicts)
        md_count = await self.index_models(model_dicts)
        tr_count = await self.index_tracks(track_dicts)

        result = {"companies": co_count, "models": md_count, "tracks": tr_count}
        logger.info("Reindex complete: %s", result)
        return result

    async def search(self, query: str, index: str = "vehicle_models,companies,tracks", page: int = 1, page_size: int = 20) -> list[dict]:
        client = await self.get_client()
        if not client:
            return []
        try:
            resp = await client.search(
                index=index,
                body={
                    "query": {
                        "multi_match": {
                            "query": query,
                            "type": "best_fields",
                            "fields": [
                                "model_name^3", "name^3",
                                "company_name^2", "legal_name^2",
                                "trim^2", "description",
                                "city", "country",
                            ],
                            "fuzziness": "AUTO",
                        }
                    },
                    "from": (page - 1) * page_size,
                    "size": page_size,
                },
            )
            results = []
            for hit in resp["hits"]["hits"]:
                source = hit["_source"]
                source["_index"] = hit["_index"]
                source["_score"] = hit["_score"]
                source["id"] = hit["_id"]
                results.append(source)
            return results
        except Exception as e:
            logger.error("ES search failed: %s", e)
            return []

    async def autocomplete(self, prefix: str, index: str = "vehicle_models,companies,tracks", size: int = 8) -> list[str]:
        client = await self.get_client()
        if not client:
            return []
        try:
            resp = await client.search(
                index=index,
                body={
                    "query": {
                        "prefix": {
                            "suggest.input": {"value": prefix.lower()}
                        }
                    },
                    "size": size,
                    "_source": False,
                },
            )
            return [hit["_id"] for hit in resp["hits"]["hits"]]
        except Exception as e:
            logger.error("ES autocomplete failed: %s", e)
            return []


search_indexer = SearchIndexer()
