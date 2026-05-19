import logging
import re
import threading
from typing import Any, Callable, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

_MANUFACTURER_ALIASES: Dict[str, str] = {
    "bayerische motoren werke": "bmw",
    "mercedes benz": "mercedes-benz",
    "daimler ag": "mercedes-benz",
    "volkswagen ag": "volkswagen",
    "vw": "volkswagen",
    "ferrari s.p.a.": "ferrari",
    "ferrari spa": "ferrari",
    "porsche ag": "porsche",
    "dr. ing. h.c. f. porsche ag": "porsche",
    "lamborghini s.p.a.": "lamborghini",
    "automobili lamborghini": "lamborghini",
    "rolls royce": "rolls-royce",
    "rolls-royce motor cars": "rolls-royce",
    "alpine renault": "alpine",
    "renault sport": "renault",
    "aston martin lagonda": "aston-martin",
    "aston martin": "aston-martin",
    "alfa romeo s.p.a.": "alfa-romeo",
    "land rover": "land-rover",
    "mclaren automotive": "mclaren",
    "mclaren racing": "mclaren",
}


def _levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    prev = range(len(b) + 1)
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j] + 1, prev[j + 1] + 1, prev[j] + cost))
        prev = curr
    return prev[-1]


def _fuzz_ratio(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    dist = _levenshtein(a, b)
    max_len = max(len(a), len(b))
    return 1.0 - (dist / max_len)


class DeduplicationService:
    def __init__(self) -> None:
        self._lock = threading.Lock()

    def find_duplicates(self, dataset: List[dict], keys: List[str], threshold: float = 0.85) -> List[List[dict]]:
        groups: List[List[dict]] = []
        assigned: set = set()
        for i, item_a in enumerate(dataset):
            if i in assigned:
                continue
            group: List[dict] = [item_a]
            assigned.add(i)
            for j, item_b in enumerate(dataset):
                if j in assigned or i == j:
                    continue
                if self._is_duplicate(item_a, item_b, keys, threshold):
                    group.append(item_b)
                    assigned.add(j)
            if len(group) > 1:
                groups.append(group)
        return groups

    def deduplicate(self, dataset: List[dict], keys: List[str], strategy: str = "keep_first") -> List[dict]:
        groups = self.find_duplicates(dataset, keys)
        seen: set = set()
        result: List[dict] = []

        strategy_map: Dict[str, Callable[[List[dict]], dict]] = {
            "keep_first": lambda g: g[0],
            "keep_last": lambda g: g[-1],
            "merge_best": self.merge_duplicates,
            "keep_highest_hp": lambda g: max(g, key=lambda x: x.get("hp") or 0),
            "keep_highest_score": lambda g: max(g, key=lambda x: x.get("score") or x.get("rating") or 0),
        }
        picker = strategy_map.get(strategy, strategy_map["keep_first"])

        for group in groups:
            winner = picker(group)
            winner_id = id(winner)
            for item in group:
                seen.add(id(item))
            result.append(winner)

        for item in dataset:
            if id(item) not in seen:
                result.append(item)

        logger.info("Deduplication: %d input -> %d output (removed %d duplicates)",
                     len(dataset), len(result), len(dataset) - len(result))
        return result

    def merge_duplicates(self, duplicate_group: List[dict]) -> dict:
        merged: dict = {}
        for item in duplicate_group:
            for key, value in item.items():
                if key not in merged or merged[key] is None:
                    if value is not None and value != "" and value != []:
                        merged[key] = value
                elif isinstance(value, list) and isinstance(merged.get(key), list):
                    merged[key] = list(set(merged[key] + value))
                elif isinstance(value, dict) and isinstance(merged.get(key), dict):
                    merged[key].update(value)
        return merged

    def find_similar_by_name(self, name: str, dataset: List[dict], threshold: float = 0.7) -> List[dict]:
        norm = self.normalize_name(name)
        results: List[Tuple[float, dict]] = []
        for item in dataset:
            item_name = self.normalize_name(item.get("name", ""))
            ratio = _fuzz_ratio(norm, item_name)
            if ratio >= threshold:
                results.append((ratio, item))
        results.sort(key=lambda x: x[0], reverse=True)
        return [item for _, item in results]

    def get_duplicate_stats(self, dataset: List[dict], keys: List[str]) -> dict:
        groups = self.find_duplicates(dataset, keys, threshold=0.95)
        duplicate_ids: set = set()
        for group in groups:
            for item in group:
                duplicate_ids.add(id(item))
        return {
            "total_records": len(dataset),
            "unique_records": len(dataset) - len(duplicate_ids) + len(groups),
            "duplicate_count": len(duplicate_ids) - len(groups),
            "duplicate_groups": len(groups),
            "duplicate_percent": round(
                (len(duplicate_ids) - len(groups)) / max(len(dataset), 1) * 100, 2
            ),
        }

    def normalize_name(self, name: str) -> str:
        if not name:
            return ""
        name = name.lower().strip()
        name = re.sub(r"[^a-z0-9\s\-']", "", name)
        name = re.sub(r"\s+", " ", name)
        name = _MANUFACTURER_ALIASES.get(name, name)
        return name

    def _is_duplicate(self, a: dict, b: dict, keys: List[str], threshold: float) -> bool:
        scores: List[float] = []
        for key in keys:
            va = str(a.get(key, ""))
            vb = str(b.get(key, ""))
            scores.append(_fuzz_ratio(va, vb))
        return (sum(scores) / len(scores)) >= threshold if scores else False
