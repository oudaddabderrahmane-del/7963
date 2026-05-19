import asyncio
import hashlib
import logging
import time
from typing import (Any, Callable, Dict, List, Optional,
                    Tuple, TypeVar, Union)
from dataclasses import dataclass, field
from enum import Enum

from elasticsearch import AsyncElasticsearch, helpers
from elasticsearch.exceptions import (ConnectionError, NotFoundError,
                                       RequestError, TransportError)
from elasticsearch.connection import create_ssl_context

from app.config import settings

logger = logging.getLogger("7963.elasticsearch_manager")

T = TypeVar("T")


class IndexSettingsTemplates:
    @staticmethod
    def fast_search() -> Dict:
        return {
            "index": {
                "number_of_shards": settings.elasticsearch_number_of_shards,
                "number_of_replicas": settings.elasticsearch_number_of_replicas,
                "refresh_interval": settings.elasticsearch_refresh_interval,
                "translog.durability": "async",
                "translog.sync_interval": "5s",
                "search.idle.after": "30s",
            }
        }

    @staticmethod
    def log_analytics() -> Dict:
        return {
            "index": {
                "number_of_shards": 3,
                "number_of_replicas": 0,
                "refresh_interval": "-1",
                "translog.durability": "async",
                "translog.sync_interval": "30s",
                "sort.field": "@timestamp",
                "sort.order": "desc",
                "codec": "best_compression",
            }
        }

    @staticmethod
    def autocomplete_analyzer() -> Dict:
        return {
            "analysis": {
                "filter": {
                    "autocomplete_filter": {
                        "type": "edge_ngram",
                        "min_gram": 2,
                        "max_gram": 20,
                    },
                    "shingle_filter": {
                        "type": "shingle",
                        "min_shingle_size": 2,
                        "max_shingle_size": 3,
                    },
                    "stopwords_filter": {
                        "type": "stop",
                        "stopwords": "_english_",
                    },
                    "stemmer_filter": {
                        "type": "stemmer",
                        "language": "english",
                    },
                },
                "analyzer": {
                    "autocomplete": {
                        "type": "custom",
                        "tokenizer": "standard",
                        "filter": [
                            "lowercase",
                            "autocomplete_filter",
                        ],
                    },
                    "search_analyzer": {
                        "type": "custom",
                        "tokenizer": "standard",
                        "filter": [
                            "lowercase",
                            "stopwords_filter",
                            "stemmer_filter",
                        ],
                    },
                    "shingle_analyzer": {
                        "type": "custom",
                        "tokenizer": "standard",
                        "filter": [
                            "lowercase",
                            "shingle_filter",
                        ],
                    },
                },
                "normalizer": {
                    "lowercase_normalizer": {
                        "type": "custom",
                        "filter": ["lowercase", "asciifolding"],
                    }
                },
            }
        }


class IndexMappingTemplates:
    VEHICLE = {
        "properties": {
            "id": {"type": "keyword"},
            "make": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {
                    "keyword": {"type": "keyword"},
                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                },
            },
            "model": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {
                    "keyword": {"type": "keyword"},
                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                },
            },
            "year": {"type": "integer"},
            "price": {"type": "float"},
            "category": {"type": "keyword"},
            "subcategory": {"type": "keyword"},
            "description": {
                "type": "text",
                "analyzer": "search_analyzer",
            },
            "features": {"type": "keyword"},
            "specs": {"type": "flattened"},
            "tags": {"type": "keyword"},
            "image_url": {"type": "keyword", "index": False},
            "rating": {"type": "float"},
            "review_count": {"type": "integer"},
            "availability": {"type": "keyword"},
            "location": {"type": "geo_point"},
            "created_at": {"type": "date"},
            "updated_at": {"type": "date"},
            "embedding": {
                "type": "dense_vector",
                "dims": settings.vector_dimension,
                "index": True,
                "similarity": "cosine",
            },
        },
        "dynamic_templates": [
            {"specs_*": {"match_mapping_type": "string", "mapping": {"type": "keyword"}}},
        ],
    }

    PRODUCT = {
        "properties": {
            "id": {"type": "keyword"},
            "name": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {
                    "keyword": {"type": "keyword"},
                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                },
            },
            "brand": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {"keyword": {"type": "keyword"}},
            },
            "description": {"type": "text", "analyzer": "search_analyzer"},
            "category": {"type": "keyword"},
            "subcategory": {"type": "keyword"},
            "price": {"type": "float"},
            "compare_at_price": {"type": "float"},
            "currency": {"type": "keyword"},
            "sku": {"type": "keyword"},
            "upc": {"type": "keyword"},
            "stock_quantity": {"type": "integer"},
            "is_in_stock": {"type": "boolean"},
            "attributes": {"type": "flattened"},
            "tags": {"type": "keyword"},
            "image_urls": {"type": "keyword", "index": False},
            "rating": {"type": "float"},
            "review_count": {"type": "integer"},
            "seller_id": {"type": "keyword"},
            "created_at": {"type": "date"},
            "updated_at": {"type": "date"},
            "embedding": {
                "type": "dense_vector",
                "dims": settings.vector_dimension,
                "index": True,
                "similarity": "cosine",
            },
        },
    }

    TRACK = {
        "properties": {
            "id": {"type": "keyword"},
            "name": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {
                    "keyword": {"type": "keyword"},
                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                },
            },
            "description": {"type": "text", "analyzer": "search_analyzer"},
            "country": {"type": "keyword"},
            "city": {"type": "keyword"},
            "length_km": {"type": "float"},
            "turns": {"type": "integer"},
            "elevation_change": {"type": "float"},
            "surface_type": {"type": "keyword"},
            "difficulty": {"type": "keyword"},
            "location": {"type": "geo_point"},
            "tags": {"type": "keyword"},
            "rating": {"type": "float"},
            "created_at": {"type": "date"},
        },
    }

    VIDEO = {
        "properties": {
            "id": {"type": "keyword"},
            "title": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {
                    "keyword": {"type": "keyword"},
                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                },
            },
            "description": {"type": "text", "analyzer": "search_analyzer"},
            "tags": {"type": "keyword"},
            "category": {"type": "keyword"},
            "duration": {"type": "integer"},
            "view_count": {"type": "integer"},
            "like_count": {"type": "integer"},
            "comment_count": {"type": "integer"},
            "share_count": {"type": "integer"},
            "uploader_id": {"type": "keyword"},
            "thumbnail_url": {"type": "keyword", "index": False},
            "video_url": {"type": "keyword", "index": False},
            "is_livestream": {"type": "boolean"},
            "is_short": {"type": "boolean"},
            "created_at": {"type": "date"},
        },
    }

    TELEMETRY = {
        "properties": {
            "id": {"type": "keyword"},
            "vehicle_id": {"type": "keyword"},
            "session_id": {"type": "keyword"},
            "timestamp": {"type": "date"},
            "speed": {"type": "float"},
            "rpm": {"type": "float"},
            "throttle_position": {"type": "float"},
            "brake_pressure": {"type": "float"},
            "steering_angle": {"type": "float"},
            "gps_lat": {"type": "float"},
            "gps_lon": {"type": "float"},
            "altitude": {"type": "float"},
            "acceleration_x": {"type": "float"},
            "acceleration_y": {"type": "float"},
            "acceleration_z": {"type": "float"},
            "gyro_x": {"type": "float"},
            "gyro_y": {"type": "float"},
            "gyro_z": {"type": "float"},
            "engine_temp": {"type": "float"},
            "oil_temp": {"type": "float"},
            "oil_pressure": {"type": "float"},
            "fuel_level": {"type": "float"},
            "tire_pressure_fl": {"type": "float"},
            "tire_pressure_fr": {"type": "float"},
            "tire_pressure_rl": {"type": "float"},
            "tire_pressure_rr": {"type": "float"},
            "lap_number": {"type": "integer"},
            "lap_time": {"type": "float"},
            "sector_times": {"type": "float"},
            "gear": {"type": "integer"},
            "clutch_position": {"type": "float"},
            "drs_active": {"type": "boolean"},
            "abs_active": {"type": "boolean"},
            "traction_control_active": {"type": "boolean"},
        },
    }

    USER = {
        "properties": {
            "id": {"type": "keyword"},
            "username": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {
                    "keyword": {"type": "keyword"},
                    "autocomplete": {"type": "text", "analyzer": "autocomplete"},
                },
            },
            "display_name": {
                "type": "text",
                "analyzer": "search_analyzer",
                "fields": {"keyword": {"type": "keyword"}},
            },
            "bio": {"type": "text", "analyzer": "search_analyzer"},
            "tags": {"type": "keyword"},
            "follower_count": {"type": "integer"},
            "following_count": {"type": "integer"},
            "post_count": {"type": "integer"},
            "avatar_url": {"type": "keyword", "index": False},
            "created_at": {"type": "date"},
        },
    }


class SearchQueryBuilder:
    @staticmethod
    def build_match_query(field: str, query: str,
                           fuzziness: str = "AUTO",
                           boost: float = 1.0) -> Dict:
        return {
            "match": {
                field: {
                    "query": query,
                    "fuzziness": fuzziness,
                    "boost": boost,
                }
            }
        }

    @staticmethod
    def build_multi_match(query: str, fields: List[str],
                           fuzziness: str = "AUTO",
                           tie_breaker: float = 0.3,
                           boost: float = 1.0) -> Dict:
        return {
            "multi_match": {
                "query": query,
                "fields": [f"^{b}" for b in fields] if boost != 1.0 else fields,
                "type": "best_fields",
                "fuzziness": fuzziness,
                "tie_breaker": tie_breaker,
            }
        }

    @staticmethod
    def build_autocomplete(field: str, query: str) -> Dict:
        return {
            "match_phrase_prefix": {
                field: {
                    "query": query,
                    "max_expansions": 10,
                    "slop": 2,
                }
            }
        }

    @staticmethod
    def build_term_filter(field: str, value: Any) -> Dict:
        return {"term": {field: value}}

    @staticmethod
    def build_terms_filter(field: str, values: List[Any]) -> Dict:
        return {"terms": {field: values}}

    @staticmethod
    def build_range_filter(field: str,
                            gte: Optional[Any] = None,
                            lte: Optional[Any] = None) -> Dict:
        range_dict = {}
        if gte is not None:
            range_dict["gte"] = gte
        if lte is not None:
            range_dict["lte"] = lte
        return {"range": {field: range_dict}}

    @staticmethod
    def build_geo_distance(field: str, lat: float, lon: float,
                            distance: str = "50km") -> Dict:
        return {
            "geo_distance": {
                "distance": distance,
                field: {"lat": lat, "lon": lon},
            }
        }

    @staticmethod
    def build_geo_bounding_box(field: str, top_left: Tuple[float, float],
                                bottom_right: Tuple[float, float]) -> Dict:
        return {
            "geo_bounding_box": {
                field: {
                    "top_left": {"lat": top_left[0], "lon": top_left[1]},
                    "bottom_right": {"lat": bottom_right[0], "lon": bottom_right[1]},
                }
            }
        }

    @staticmethod
    def build_function_score(query: Dict,
                              field: str,
                              factor: float = 1.0,
                              modifier: str = "log1p",
                              weight: float = 1.0) -> Dict:
        return {
            "function_score": {
                "query": query,
                "functions": [
                    {
                        "field_value_factor": {
                            "field": field,
                            "factor": factor,
                            "modifier": modifier,
                        },
                        "weight": weight,
                    }
                ],
                "score_mode": "multiply",
                "boost_mode": "multiply",
            }
        }

    @staticmethod
    def build_boosted_query(query: str,
                             search_fields: List[str],
                             boost_fields: Dict[str, float],
                             filters: Optional[List[Dict]] = None,
                             fuzziness: str = "AUTO") -> Dict:
        must = [SearchQueryBuilder.build_multi_match(query, search_fields, fuzziness)]
        should = [
            {"match": {field: {"query": query, "boost": boost}}}
            for field, boost in boost_fields.items()
        ]
        body = {
            "bool": {
                "must": must,
                "should": should,
            }
        }
        if filters:
            body["bool"]["filter"] = filters
        return body

    @staticmethod
    def build_combined_query(
        query: Optional[str] = None,
        filters: Optional[List[Dict]] = None,
        sorts: Optional[List[Dict]] = None,
        aggs: Optional[Dict] = None,
        vector_embedding: Optional[List[float]] = None,
        vector_field: str = "embedding",
        vector_boost: float = 0.5,
        min_score: Optional[float] = None,
    ) -> Dict:
        body: Dict[str, Any] = {}
        must_clauses = []
        should_clauses = []

        if query:
            must_clauses.append(
                SearchQueryBuilder.build_multi_match(query, ["*"], "AUTO")
            )

        if vector_embedding:
            script_score = {
                "script_score": {
                    "query": {"match_all": {}},
                    "script": {
                        "source": f"cosineSimilarity(params.query_vector, '{vector_field}') + 1.0",
                        "params": {"query_vector": vector_embedding},
                    },
                }
            }
            body["script_score"] = script_score
            if query:
                body["query"] = {
                    "bool": {
                        "must": must_clauses,
                        "should": should_clauses,
                    }
                }

        if must_clauses or filters:
            bool_clause: Dict[str, Any] = {}
            if must_clauses:
                bool_clause["must"] = must_clauses
            if filters:
                bool_clause["filter"] = filters
            if should_clauses:
                bool_clause["should"] = should_clauses
            body["query"] = {"bool": bool_clause}

        if sorts:
            body["sort"] = sorts
        if aggs:
            body["aggs"] = aggs
        if min_score is not None:
            body["min_score"] = min_score

        return body

    @staticmethod
    def build_completion_suggester(field: str, prefix: str, size: int = 5) -> Dict:
        return {
            "suggest": {
                "autocomplete": {
                    "prefix": prefix,
                    "completion": {
                        "field": field,
                        "size": size,
                        "fuzzy": {
                            "fuzziness": 2,
                        },
                    },
                }
            }
        }

    @staticmethod
    def build_more_like_this(fields: List[str], like_text: str,
                              min_term_freq: int = 1,
                              max_query_terms: int = 12) -> Dict:
        return {
            "more_like_this": {
                "fields": fields,
                "like": like_text,
                "min_term_freq": min_term_freq,
                "max_query_terms": max_query_terms,
            }
        }


class ElasticsearchManager:
    def __init__(self):
        self._client: Optional[AsyncElasticsearch] = None
        self._index_templates: Dict[str, Dict] = {}
        self._index_mappings: Dict[str, Dict] = {
            "vehicles": IndexMappingTemplates.VEHICLE,
            "motorcycles": IndexMappingTemplates.VEHICLE,
            "products": IndexMappingTemplates.PRODUCT,
            "tracks": IndexMappingTemplates.TRACK,
            "videos": IndexMappingTemplates.VIDEO,
            "short_videos": IndexMappingTemplates.VIDEO,
            "telemetry": IndexMappingTemplates.TELEMETRY,
            "users": IndexMappingTemplates.USER,
        }
        self._query_builder = SearchQueryBuilder()
        self._stats = {
            "searches": 0, "indexed": 0, "errors": 0,
            "avg_query_time_ms": 0.0
        }
        self._total_query_time: float = 0.0

    async def initialize(self):
        kwargs = {
            "hosts": settings.elasticsearch_hosts,
            "verify_certs": settings.elasticsearch_verify_certs,
            "retry_on_timeout": True,
            "max_retries": settings.elasticsearch_max_retries,
            "request_timeout": 30,
            "http_compress": True,
        }
        if settings.elasticsearch_cloud_id:
            kwargs["cloud_id"] = settings.elasticsearch_cloud_id
        if settings.elasticsearch_api_key:
            kwargs["api_key"] = settings.elasticsearch_api_key
        if settings.elasticsearch_username and settings.elasticsearch_password:
            kwargs["http_auth"] = (
                settings.elasticsearch_username,
                settings.elasticsearch_password,
            )

        self._client = AsyncElasticsearch(**kwargs)

        if not await self._client.ping():
            logger.warning("Elasticsearch not reachable, will retry on first use")
        else:
            logger.info("Elasticsearch connection established")
            await self._setup_templates()

    async def _setup_templates(self):
        template = {
            "index_patterns": ["*"],
            "template": {
                "settings": IndexSettingsTemplates.fast_search(),
                "mappings": {
                    "dynamic_templates": [
                        {
                            "strings_as_keyword": {
                                "match_mapping_type": "string",
                                "mapping": {"type": "keyword"},
                            }
                        },
                        {
                            "integers_as_integer": {
                                "match_mapping_type": "long",
                                "mapping": {"type": "integer"},
                            }
                        },
                    ],
                    "properties": {
                        "@timestamp": {"type": "date"},
                        "embedding": {
                            "type": "dense_vector",
                            "dims": settings.vector_dimension,
                            "index": True,
                            "similarity": "cosine",
                        },
                    },
                },
            },
        }
        try:
            await self._client.indices.put_index_template(
                name="global_template", body=template
            )
            for index_name, mapping in self._index_mappings.items():
                await self._ensure_index(index_name, mapping)
            logger.info(f"ES templates setup for {len(self._index_mappings)} indices")
        except Exception as e:
            logger.error(f"ES template setup error: {e}")

    async def _ensure_index(self, index_name: str, mapping: Dict):
        exists = await self._client.indices.exists(index=index_name)
        if not exists:
            body = {
                "settings": IndexSettingsTemplates.fast_search(),
                "mappings": {
                    **mapping,
                    "dynamic_templates": [
                        {
                            "strings_as_keyword": {
                                "match_mapping_type": "string",
                                "mapping": {"type": "keyword"},
                            }
                        },
                    ],
                },
            }
            try:
                await self._client.indices.create(index=index_name, body=body)
                logger.info(f"Created ES index: {index_name}")
            except Exception as e:
                logger.error(f"Create index error {index_name}: {e}")

    async def shutdown(self):
        if self._client:
            await self._client.close()

    @property
    def client(self) -> AsyncElasticsearch:
        if not self._client:
            raise RuntimeError("Elasticsearch client not initialized")
        return self._client

    async def index_document(self, index: str, doc_id: str,
                              document: Dict,
                              refresh: Optional[str] = None):
        try:
            result = await self.client.index(
                index=index,
                id=doc_id,
                body=document,
                refresh=refresh,
            )
            self._stats["indexed"] += 1
            return result
        except Exception as e:
            self._stats["errors"] += 1
            logger.error(f"ES index error [{index}/{doc_id}]: {e}")
            raise

    async def bulk_index(self, index: str, documents: List[Dict],
                          id_field: str = "id",
                          batch_size: Optional[int] = None,
                          raise_on_error: bool = False):
        batch = batch_size or settings.elasticsearch_batch_size
        success = 0
        errors = 0

        for i in range(0, len(documents), batch):
            batch_docs = documents[i:i + batch]
            actions = [
                {
                    "_index": index,
                    "_id": doc.get(id_field),
                    "_source": doc,
                }
                for doc in batch_docs
            ]
            try:
                results = await helpers.async_bulk(
                    self.client,
                    actions,
                    raise_on_error=raise_on_error,
                    chunk_size=batch,
                )
                if isinstance(results, tuple):
                    success += results[0]
                    errors += results[1]
                else:
                    success += len(batch_docs)
            except Exception as e:
                errors += len(batch_docs)
                logger.error(f"ES bulk index error [{index}]: {e}")
                if raise_on_error:
                    raise

        self._stats["indexed"] += success
        return {"success": success, "errors": errors}

    async def search(self, index: Union[str, List[str]], query: Dict,
                      size: int = 20,
                      from_: int = 0,
                      sort: Optional[List[Dict]] = None,
                      source: Optional[Union[bool, List[str]]] = None,
                      aggs: Optional[Dict] = None,
                      search_after: Optional[List[Any]] = None,
                      track_total_hits: Union[bool, int] = True,
                      timeout: str = "10s") -> Dict:
        start = time.time()
        body: Dict[str, Any] = {"query": query}

        if sort:
            body["sort"] = sort
        if aggs:
            body["aggs"] = aggs
        if search_after:
            body["search_after"] = search_after
        if source is not None:
            body["_source"] = source

        try:
            result = await self.client.search(
                index=index,
                body=body,
                size=size,
                from_=from_,
                track_total_hits=track_total_hits,
                timeout=timeout,
            )
            elapsed = (time.time() - start) * 1000
            self._stats["searches"] += 1
            self._total_query_time += elapsed
            self._stats["avg_query_time_ms"] = (
                self._total_query_time / self._stats["searches"]
            )
            return result
        except Exception as e:
            self._stats["errors"] += 1
            logger.error(f"ES search error [{index}]: {e}")
            raise

    async def autocomplete(self, index: str, field: str,
                            prefix: str, size: int = 5) -> List[str]:
        suggest = self._query_builder.build_completion_suggester(
            field, prefix, size
        )
        try:
            result = await self.client.search(index=index, body=suggest, size=0)
            options = []
            for entry in (
                result.get("suggest", {})
                .get("autocomplete", [{}])[0]
                .get("options", [])
            ):
                options.append(entry.get("text", ""))
            return options
        except Exception as e:
            logger.error(f"ES autocomplete error: {e}")
            return []

    async def search_vehicles(self, query: str, filters: Optional[Dict] = None,
                               page: int = 1, size: int = 20) -> Dict:
        es_query = self._query_builder.build_boosted_query(
            query=query,
            search_fields=["make^3", "model^3", "description"],
            boost_fields={"make": 3.0, "model": 2.0, "year": 1.0},
        )
        if filters:
            es_query.setdefault("bool", {}).setdefault("filter", []).extend(
                self._build_filters(filters)
            )
        return await self.search("vehicles", es_query, size=size,
                                  from_=(page - 1) * size)

    async def search_products(self, query: str, filters: Optional[Dict] = None,
                               page: int = 1, size: int = 20) -> Dict:
        es_query = self._query_builder.build_boosted_query(
            query=query,
            search_fields=["name^3", "brand^2", "description", "category"],
            boost_fields={"name": 3.0, "brand": 2.0},
        )
        if filters:
            es_query.setdefault("bool", {}).setdefault("filter", []).extend(
                self._build_filters(filters)
            )
        return await self.search("products", es_query, size=size,
                                  from_=(page - 1) * size)

    async def search_videos(self, query: str, filters: Optional[Dict] = None,
                             page: int = 1, size: int = 20) -> Dict:
        es_query = self._query_builder.build_boosted_query(
            query=query,
            search_fields=["title^3", "description", "tags"],
            boost_fields={"title": 3.0, "view_count": 1.0},
        )
        if filters:
            es_query.setdefault("bool", {}).setdefault("filter", []).extend(
                self._build_filters(filters)
            )
        return await self.search("videos", es_query, size=size,
                                  from_=(page - 1) * size)

    def _build_filters(self, filters: Dict) -> List[Dict]:
        es_filters = []
        for key, value in filters.items():
            if isinstance(value, dict):
                if "gte" in value or "lte" in value:
                    es_filters.append(
                        self._query_builder.build_range_filter(key, **value)
                    )
                elif "lat" in value and "lon" in value:
                    es_filters.append(
                        self._query_builder.build_geo_distance(
                            key, value["lat"], value["lon"],
                            value.get("distance", "50km")
                        )
                    )
            elif isinstance(value, list):
                es_filters.append(self._query_builder.build_terms_filter(key, value))
            else:
                es_filters.append(self._query_builder.build_term_filter(key, value))
        return es_filters

    async def delete_document(self, index: str, doc_id: str):
        try:
            return await self.client.delete(index=index, id=doc_id)
        except NotFoundError:
            pass
        except Exception as e:
            logger.error(f"ES delete error [{index}/{doc_id}]: {e}")
            raise

    async def update_document(self, index: str, doc_id: str,
                               update_body: Dict):
        try:
            return await self.client.update(
                index=index, id=doc_id, body={"doc": update_body}
            )
        except Exception as e:
            logger.error(f"ES update error [{index}/{doc_id}]: {e}")
            raise

    async def count(self, index: str, query: Optional[Dict] = None) -> int:
        try:
            result = await self.client.count(
                index=index, body={"query": query or {"match_all": {}}}
            )
            return result.get("count", 0)
        except Exception as e:
            logger.error(f"ES count error [{index}]: {e}")
            return 0

    async def reindex(self, source_index: str, target_index: str):
        try:
            result = await self.client.reindex(
                body={
                    "source": {"index": source_index},
                    "dest": {"index": target_index},
                },
                wait_for_completion=False,
            )
            return result.get("task")
        except Exception as e:
            logger.error(f"ES reindex error: {e}")
            raise

    async def get_stats(self) -> Dict[str, Any]:
        stats = {**self._stats}
        try:
            cluster_health = await self.client.cluster.health()
            stats["cluster"] = {
                "status": cluster_health.get("status"),
                "nodes": cluster_health.get("number_of_nodes"),
                "active_shards": cluster_health.get("active_shards"),
            }
            node_info = await self.client.nodes.info()
            stats["node_count"] = len(node_info.get("nodes", {}))
        except Exception:
            pass
        return stats

    async def delete_index(self, index: str):
        try:
            await self.client.indices.delete(index=index)
            logger.info(f"Deleted ES index: {index}")
        except NotFoundError:
            pass
        except Exception as e:
            logger.error(f"ES delete index error: {e}")


es_manager = ElasticsearchManager()
query_builder = SearchQueryBuilder()
