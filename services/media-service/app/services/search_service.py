import json
from datetime import datetime
from typing import Any

from app.config import settings

try:
    from elasticsearch import AsyncElasticsearch
    es_client = AsyncElasticsearch(
        hosts=[settings.ELASTICSEARCH_URL],
        request_timeout=30,
        max_retries=3,
        retry_on_timeout=True,
    )
except Exception:
    es_client = None

INDEX_MEDIA = "media"
INDEX_USERS = "users"
INDEX_VEHICLES = "vehicles"
INDEX_JOBS = "jobs"
INDEX_COMPANIES = "companies"
INDEX_TRACKS = "tracks"

INDEX_SETTINGS = {
    "settings": {
        "number_of_shards": 3,
        "number_of_replicas": 1,
        "analysis": {
            "analyzer": {
                "autocomplete": {
                    "tokenizer": "autocomplete",
                    "filter": ["lowercase"],
                },
            },
            "tokenizer": {
                "autocomplete": {
                    "type": "edge_ngram",
                    "min_gram": 1,
                    "max_gram": 20,
                    "token_chars": ["letter", "digit"],
                },
            },
        },
    },
    "mappings": {
        "properties": {
            "id": {"type": "keyword"},
            "title": {
                "type": "text",
                "analyzer": "standard",
                "fields": {
                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                    "keyword": {"type": "keyword"},
                },
            },
            "description": {"type": "text", "analyzer": "standard"},
            "content_type": {"type": "keyword"},
            "user_id": {"type": "keyword"},
            "user_name": {"type": "text"},
            "tags": {"type": "keyword"},
            "category": {"type": "keyword"},
            "view_count": {"type": "long"},
            "duration": {"type": "float"},
            "created_at": {"type": "date"},
            "location": {"type": "geo_point"},
            "status": {"type": "keyword"},
            "thumbnail": {"type": "keyword"},
            "metadata": {"type": "object", "enabled": False},
        },
    },
}


async def ensure_indexes():
    if not es_client:
        return
    for index_name in [INDEX_MEDIA, INDEX_USERS, INDEX_VEHICLES, INDEX_JOBS, INDEX_COMPANIES, INDEX_TRACKS]:
        try:
            exists = await es_client.indices.exists(index=index_name)
            if not exists:
                index_body = dict(INDEX_SETTINGS)
                if index_name == INDEX_USERS:
                    index_body["mappings"] = {
                        "properties": {
                            "id": {"type": "keyword"},
                            "username": {
                                "type": "text",
                                "fields": {
                                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                                    "keyword": {"type": "keyword"},
                                },
                            },
                            "display_name": {"type": "text"},
                            "bio": {"type": "text"},
                            "role": {"type": "keyword"},
                            "follower_count": {"type": "long"},
                            "location": {"type": "text"},
                            "avatar": {"type": "keyword"},
                            "created_at": {"type": "date"},
                        },
                    }
                await es_client.indices.create(index=index_name, body=index_body)
        except Exception:
            pass


async def index_document(index: str, doc_id: str, body: dict) -> bool:
    if not es_client:
        return False
    try:
        await es_client.index(index=index, id=doc_id, body=body, refresh="wait_for")
        return True
    except Exception:
        return False


async def remove_document(index: str, doc_id: str) -> bool:
    if not es_client:
        return False
    try:
        await es_client.delete(index=index, id=doc_id, ignore=[404])
        return True
    except Exception:
        return False


async def search(
    query: str,
    indices: list[str] | None = None,
    page: int = 1,
    page_size: int = 20,
    filters: dict | None = None,
    sort_by: str | None = None,
) -> dict:
    if not es_client:
        return _fallback_search(query, indices, page, page_size)

    targets = indices or [INDEX_MEDIA, INDEX_USERS, INDEX_VEHICLES, INDEX_JOBS, INDEX_COMPANIES, INDEX_TRACKS]

    must_conditions = [
        {
            "multi_match": {
                "query": query,
                "fields": ["title^3", "description^2", "username^3", "display_name^3", "name^3", "tags"],
                "type": "best_fields",
                "fuzziness": "AUTO",
            },
        },
    ]

    if filters:
        for key, value in filters.items():
            if value:
                must_conditions.append({"term": {key: value}})

    query_body = {
        "query": {
            "bool": {
                "must": must_conditions,
            },
        },
        "from": (page - 1) * page_size,
        "size": page_size,
        "highlight": {
            "fields": {
                "title": {"number_of_fragments": 0},
                "description": {"fragment_size": 100, "number_of_fragments": 1},
            },
        },
    }

    if sort_by:
        query_body["sort"] = [{sort_by: {"order": "desc"}}]
    else:
        query_body["sort"] = [{"_score": {"order": "desc"}}]

    results = {"items": [], "total": 0, "page": page, "page_size": page_size, "query": query}

    for index in targets:
        try:
            resp = await es_client.search(index=index, body=query_body)
            hits = resp.get("hits", {}).get("hits", [])
            for hit in hits:
                source = hit["_source"]
                source["_index"] = index
                source["_score"] = hit["_score"]
                highlights = hit.get("highlight", {})
                if highlights:
                    source["_highlight"] = highlights
                results["items"].append(source)
            results["total"] += resp.get("hits", {}).get("total", {}).get("value", 0)
        except Exception:
            pass

    results["items"].sort(key=lambda x: x.get("_score", 0), reverse=True)
    results["items"] = results["items"][:page_size]

    return results


async def autocomplete(query: str, index: str | None = None) -> list[dict]:
    if not es_client:
        return []

    targets = [index] if index else [INDEX_MEDIA, INDEX_USERS, INDEX_VEHICLES, INDEX_COMPANIES]
    results = []

    for idx in targets:
        try:
            resp = await es_client.search(
                index=idx,
                body={
                    "query": {
                        "multi_match": {
                            "query": query,
                            "fields": ["title.autocomplete", "username.autocomplete", "display_name.autocomplete"],
                            "type": "phrase_prefix",
                        },
                    },
                    "size": 5,
                    "_source": ["id", "title", "username", "display_name", "thumbnail", "avatar", "content_type"],
                },
            )
            for hit in resp.get("hits", {}).get("hits", []):
                source = hit["_source"]
                source["_index"] = idx
                results.append(source)
        except Exception:
            pass

    return results[:10]


async def get_trending_searches() -> list[str]:
    if not es_client:
        return ["motorsport", "hypercar", "drift", "track day", "sim racing"]
    try:
        resp = await es_client.search(
            index=INDEX_MEDIA,
            body={
                "size": 0,
                "aggs": {
                    "trending": {
                        "significant_text": {
                            "field": "title",
                            "size": 10,
                        },
                    },
                },
            },
        )
        buckets = resp.get("aggregations", {}).get("trending", {}).get("buckets", [])
        return [b["key"] for b in buckets]
    except Exception:
        return ["motorsport", "hypercar", "drift", "track day", "sim racing"]


def _fallback_search(query: str, indices: list[str] | None, page: int, page_size: int) -> dict:
    return {
        "items": [],
        "total": 0,
        "page": page,
        "page_size": page_size,
        "query": query,
        "note": "Elasticsearch not available",
    }


async def close():
    if es_client:
        await es_client.close()
