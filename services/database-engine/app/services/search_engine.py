import logging
import re
import threading
from collections import defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple

from app.config import settings
from app.models.models import SearchResult

logger = logging.getLogger(__name__)


class SearchEngine:
    def __init__(self, redis_client=None, es_client=None) -> None:
        self._redis = redis_client
        self._es = es_client
        self._lock = threading.Lock()
        self._inverted_index: Dict[str, Dict[str, List[Tuple[str, float]]]] = {}
        self._datasets: Dict[str, List[dict]] = {}
        self._all_tokens: Set[str] = set()
        self._token_to_types: Dict[str, Set[str]] = defaultdict(set)

    def build_search_index(self, datasets: Dict[str, List[dict]]) -> None:
        with self._lock:
            self._datasets = datasets
            self._inverted_index.clear()
            self._all_tokens.clear()
            self._token_to_types.clear()

            for dataset_name, records in datasets.items():
                for record in records:
                    search_text = record.get("search_text", "") or ""
                    record_type = record.get("type", dataset_name.rstrip("s"))
                    record_id = str(record.get("id", ""))
                    tokens = self._tokenize(search_text)

                    for token in tokens:
                        self._all_tokens.add(token)
                        self._token_to_types[token].add(record_type)
                        if token not in self._inverted_index:
                            self._inverted_index[token] = {}
                        if dataset_name not in self._inverted_index[token]:
                            self._inverted_index[token][dataset_name] = []
                        self._inverted_index[token][dataset_name].append((record_id, 1.0))

            logger.info("Search index built: %d tokens, %d datasets",
                        len(self._all_tokens), len(datasets))

    def search(self, query: str, types: Optional[List[str]] = None,
               limit: int = 20, offset: int = 0) -> List[SearchResult]:
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scores: Dict[str, SearchResult] = {}
        for qt in query_tokens:
            for token, datasets_index in self._inverted_index.items():
                if qt in token or token.startswith(qt) or qt.startswith(token):
                    for ds_name, entries in datasets_index.items():
                        ds = self._datasets.get(ds_name, [])
                        lookup = {str(r.get("id", "")): r for r in ds}
                        for rec_id, _ in entries:
                            if rec_id in scores:
                                scores[rec_id].score += 1.0
                                continue
                            record = lookup.get(rec_id)
                            if record is None:
                                continue
                            rtype = record.get("type", ds_name.rstrip("s"))
                            if types and rtype not in types:
                                continue
                            scores[rec_id] = SearchResult(
                                id=rec_id,
                                type=rtype,
                                score=1.0,
                                data=record,
                            )

        sorted_results = sorted(scores.values(), key=lambda x: x.score, reverse=True)
        return sorted_results[offset:offset + limit]

    def autocomplete(self, query: str, limit: int = 8) -> List[str]:
        q = query.lower().strip()
        if not q:
            return []
        matches: List[Tuple[str, int]] = []
        for token in self._all_tokens:
            if token.startswith(q):
                matches.append((token, len(token)))
        matches.sort(key=lambda x: x[1])
        return [m[0] for m in matches[:limit]]

    def fuzzy_search(self, query: str, threshold: int = 80, limit: int = 20) -> List[SearchResult]:
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        def _lev_ratio(a: str, b: str) -> float:
            if not a and not b:
                return 1.0
            if not a or not b:
                return 0.0
            la, lb = len(a), len(b)
            if la < lb:
                a, b = b, a
                la, lb = lb, la
            prev = range(lb + 1)
            for ca in a:
                curr = [prev[0] + 1]
                for j, cb in enumerate(b):
                    cost = 0 if ca == cb else 1
                    curr.append(min(curr[j] + 1, prev[j + 1] + 1, prev[j] + cost))
                prev = curr
            dist = prev[-1]
            return 1.0 - (dist / max(la, lb))

        results: Dict[str, SearchResult] = {}
        for qt in query_tokens:
            for token, datasets_index in self._inverted_index.items():
                ratio = _lev_ratio(qt, token)
                if int(ratio * 100) >= threshold:
                    for ds_name, entries in datasets_index.items():
                        ds = self._datasets.get(ds_name, [])
                        lookup = {str(r.get("id", "")): r for r in ds}
                        for rec_id, _ in entries:
                            if rec_id in results:
                                continue
                            record = lookup.get(rec_id)
                            if record is None:
                                continue
                            results[rec_id] = SearchResult(
                                id=rec_id,
                                type=record.get("type", ds_name.rstrip("s")),
                                score=ratio,
                                data=record,
                            )

        sorted_results = sorted(results.values(), key=lambda x: x.score, reverse=True)
        return sorted_results[:limit]

    def search_by_category(self, category: str, vehicle_type: Optional[str] = None,
                           limit: int = 20) -> List[SearchResult]:
        results: List[SearchResult] = []
        for ds_name, records in self._datasets.items():
            for record in records:
                if record.get("category", "").lower() != category.lower():
                    continue
                if vehicle_type and record.get("vehicle_type", "").lower() != vehicle_type.lower():
                    continue
                results.append(SearchResult(
                    id=str(record.get("id", "")),
                    type=record.get("type", ds_name.rstrip("s")),
                    score=1.0,
                    data=record,
                ))
        return results[:limit]

    def search_by_company(self, company_name: str, limit: int = 20) -> List[SearchResult]:
        results: List[SearchResult] = []
        for ds_name, records in self._datasets.items():
            for record in records:
                if company_name.lower() in record.get("company", "").lower():
                    results.append(SearchResult(
                        id=str(record.get("id", "")),
                        type=record.get("type", ds_name.rstrip("s")),
                        score=1.0,
                        data=record,
                    ))
        return results[:limit]

    def search_by_country(self, country: str, type_filter: Optional[str] = None,
                          limit: int = 20) -> List[SearchResult]:
        results: List[SearchResult] = []
        for ds_name, records in self._datasets.items():
            for record in records:
                if record.get("country", "").lower() != country.lower():
                    continue
                rtype = record.get("type", ds_name.rstrip("s"))
                if type_filter and rtype != type_filter:
                    continue
                results.append(SearchResult(
                    id=str(record.get("id", "")),
                    type=rtype,
                    score=1.0,
                    data=record,
                ))
        return results[:limit]

    def search_by_year_range(self, min_year: int, max_year: int,
                             type_filter: Optional[str] = None,
                             limit: int = 20) -> List[SearchResult]:
        results: List[SearchResult] = []
        for ds_name, records in self._datasets.items():
            for record in records:
                year = record.get("year")
                if year is None or not isinstance(year, (int, float)):
                    continue
                if year < min_year or year > max_year:
                    continue
                rtype = record.get("type", ds_name.rstrip("s"))
                if type_filter and rtype != type_filter:
                    continue
                results.append(SearchResult(
                    id=str(record.get("id", "")),
                    type=rtype,
                    score=1.0,
                    data=record,
                ))
        return results[:limit]

    def search_by_specs(self, filters: dict, limit: int = 20) -> List[SearchResult]:
        results: List[SearchResult] = []
        hp_min = filters.get("hp_min")
        hp_max = filters.get("hp_max")
        weight_min = filters.get("weight_min")
        weight_max = filters.get("weight_max")
        speed_min = filters.get("speed_min")
        speed_max = filters.get("speed_max")

        for ds_name, records in self._datasets.items():
            for record in records:
                hp = record.get("hp")
                weight = record.get("weight_kg")
                speed = record.get("top_speed_kmh")
                if hp_min is not None and (hp is None or hp < hp_min):
                    continue
                if hp_max is not None and (hp is None or hp > hp_max):
                    continue
                if weight_min is not None and (weight is None or weight < weight_min):
                    continue
                if weight_max is not None and (weight is None or weight > weight_max):
                    continue
                if speed_min is not None and (speed is None or speed < speed_min):
                    continue
                if speed_max is not None and (speed is None or speed > speed_max):
                    continue
                results.append(SearchResult(
                    id=str(record.get("id", "")),
                    type=record.get("type", ds_name.rstrip("s")),
                    score=1.0,
                    data=record,
                ))
        return results[:limit]

    def get_search_suggestions(self, query: str, limit: int = 5) -> List[str]:
        return self.autocomplete(query, limit)

    def index_in_elasticsearch(self, datasets: Dict[str, List[dict]]) -> None:
        if not self._es:
            logger.warning("Elasticsearch client not available, skipping index")
            return
        try:
            for ds_name, records in datasets.items():
                index_name = ds_name.lower().replace(" ", "_")
                bulk_body: List[dict] = []
                for record in records:
                    bulk_body.append({"index": {"_index": index_name, "_id": str(record.get("id", ""))}})
                    bulk_body.append(record)
                if bulk_body:
                    self._es.bulk(body=bulk_body, refresh=True)
                    logger.info("Indexed %d records into %s", len(records), index_name)
        except Exception as exc:
            logger.exception("Elasticsearch indexing failed: %s", exc)

    def search_elasticsearch(self, query: str, types: Optional[List[str]] = None,
                             limit: int = 20) -> List[SearchResult]:
        if not self._es:
            logger.warning("Elasticsearch not available, falling back to in-memory search")
            return self.search(query, types, limit, 0)

        try:
            indices = ",".join(types) if types else "_all"
            resp = self._es.search(
                index=indices,
                body={
                    "query": {"multi_match": {"query": query, "fields": ["name^3", "search_text", "description", "tags"]}},
                    "size": limit,
                },
            )
            results: List[SearchResult] = []
            for hit in resp.get("hits", {}).get("hits", []):
                src = hit["_source"]
                results.append(SearchResult(
                    id=hit["_id"],
                    type=str(src.get("type", hit["_index"])),
                    score=hit["_score"],
                    data=src,
                ))
            return results
        except Exception as exc:
            logger.exception("ES search failed, falling back: %s", exc)
            return self.search(query, types, limit, 0)

    def _tokenize(self, text: str) -> List[str]:
        text = text.lower().strip()
        tokens = re.findall(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", text)
        return list(set(tokens))
