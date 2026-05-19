import logging
import re
from collections import defaultdict
from typing import Any

logger = logging.getLogger(__name__)


class SearchIndexGenerator:
    def generate(self, datasets: dict[str, Any]) -> dict[str, Any]:
        logger.info("Building search index from %d datasets", len(datasets))
        all_tokens: list[dict] = []
        for ds_name, records in datasets.items():
            if not isinstance(records, list):
                continue
            for record in records:
                if not isinstance(record, dict):
                    continue
                tokens = self._tokenize(record)
                for tok in tokens:
                    tok["dataset"] = ds_name
                all_tokens.extend(tokens)

        inverted_index = self._build_inverted_index(all_tokens)
        total_docs = len(set(t["id"] for t in all_tokens))
        idf_weights = self._compute_idf(inverted_index, total_docs)

        all_token_strings = list(set(t["token"] for t in all_tokens))
        autocomplete = self._build_autocomplete_index(all_token_strings)
        category_index = self._build_category_index(datasets)
        company_index = self._build_company_index(datasets)
        country_index = self._build_country_index(datasets)
        era_index = self._build_era_index(datasets)

        index = {
            "inverted_index": inverted_index,
            "idf_weights": idf_weights,
            "autocomplete": autocomplete,
            "category_index": category_index,
            "company_index": company_index,
            "country_index": country_index,
            "era_index": era_index,
            "total_docs": total_docs,
            "total_tokens": len(all_tokens),
        }
        logger.info("Search index built: %d tokens, %d docs", len(all_tokens), total_docs)
        return index

    def _tokenize(self, record: dict) -> list[dict]:
        tokens: list[dict] = []
        text_fields = [
            record.get("search_text", ""),
            record.get("name", ""),
            record.get("company", ""),
            record.get("category", ""),
        ]
        raw = " ".join(str(f) for f in text_fields if f)
        raw = raw.lower()
        raw = re.sub(r"[^a-z0-9\-'\s]", " ", raw)
        words = re.split(r"\s+", raw.strip())
        words = [w for w in words if len(w) >= 2]

        rid = record.get("id", "")
        rtype = record.get("type", record.get("vehicle_type", "unknown"))
        base_score = 1.0
        if rtype in ("vehicle", "car", "motorcycle", "truck"):
            hp = record.get("hp")
            year = record.get("year")
            if hp:
                base_score += float(hp) / 1000.0
            if year:
                base_score += (int(year) - 1900) / 200.0

        for word in words:
            tokens.append({
                "token": word,
                "id": rid,
                "type": rtype,
                "score": base_score,
                "name": record.get("name", ""),
            })
        return tokens

    def _build_inverted_index(self, tokens: list[dict]) -> dict[str, list[dict]]:
        index: dict[str, list[dict]] = defaultdict(list)
        seen: dict[str, set] = defaultdict(set)
        for tok in tokens:
            token = tok["token"]
            doc_key = f"{tok['id']}:{tok['type']}"
            if doc_key in seen[token]:
                continue
            seen[token].add(doc_key)
            index[token].append({
                "id": tok["id"],
                "type": tok["type"],
                "score": tok["score"],
                "name": tok["name"],
            })
        return dict(index)

    def _compute_idf(self, inverted_index: dict[str, list[dict]], total_docs: int) -> dict[str, float]:
        import math
        idf: dict[str, float] = {}
        for token, postings in inverted_index.items():
            df = len(postings)
            idf[token] = math.log((total_docs + 1) / (df + 1)) + 1.0
        return idf

    def _build_autocomplete_index(self, tokens: list[str]) -> dict[str, list[str]]:
        trie: dict[str, list[str]] = {}
        for token in tokens:
            for i in range(1, len(token) + 1):
                prefix = token[:i]
                if prefix not in trie:
                    trie[prefix] = []
                if len(trie[prefix]) < 20 and token not in trie[prefix]:
                    trie[prefix].append(token)
        return trie

    def _build_category_index(self, datasets: dict[str, Any]) -> dict[str, list[dict]]:
        index: dict[str, list[dict]] = defaultdict(list)
        for records in datasets.values():
            if not isinstance(records, list):
                continue
            for rec in records:
                if not isinstance(rec, dict):
                    continue
                cat = rec.get("category")
                if not cat:
                    continue
                cat_lower = cat.lower()
                index[cat_lower].append({
                    "id": rec.get("id", ""),
                    "type": rec.get("type", rec.get("vehicle_type", "unknown")),
                    "name": rec.get("name", ""),
                })
        return dict(index)

    def _build_company_index(self, datasets: dict[str, Any]) -> dict[str, list[dict]]:
        index: dict[str, list[dict]] = defaultdict(list)
        for ds_name, records in datasets.items():
            if not isinstance(records, list):
                continue
            for rec in records:
                if not isinstance(rec, dict):
                    continue
                company = rec.get("company")
                if not company:
                    continue
                co_lower = company.lower()
                index[co_lower].append({
                    "id": rec.get("id", ""),
                    "type": rec.get("type", rec.get("vehicle_type", ds_name.rstrip("s"))),
                    "name": rec.get("name", ""),
                })
        return dict(index)

    def _build_country_index(self, datasets: dict[str, Any]) -> dict[str, list[dict]]:
        index: dict[str, list[dict]] = defaultdict(list)
        for ds_name, records in datasets.items():
            if not isinstance(records, list):
                continue
            for rec in records:
                if not isinstance(rec, dict):
                    continue
                country = rec.get("country")
                if not country:
                    continue
                co_lower = country.lower()
                index[co_lower].append({
                    "id": rec.get("id", ""),
                    "type": rec.get("type", rec.get("vehicle_type", ds_name.rstrip("s"))),
                    "name": rec.get("name", ""),
                })
        return dict(index)

    def _build_era_index(self, datasets: dict[str, Any]) -> dict[str, list[dict]]:
        index: dict[str, list[dict]] = defaultdict(list)
        for ds_name, records in datasets.items():
            if not isinstance(records, list):
                continue
            for rec in records:
                if not isinstance(rec, dict):
                    continue
                year = rec.get("year") or rec.get("release_year")
                if year is None:
                    continue
                decade = (int(year) // 10) * 10
                decade_key = f"{decade}s"
                index[decade_key].append({
                    "id": rec.get("id", ""),
                    "type": rec.get("type", rec.get("vehicle_type", ds_name.rstrip("s"))),
                    "name": rec.get("name", ""),
                    "year": int(year),
                })
        return dict(index)
