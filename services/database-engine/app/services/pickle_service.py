import gzip
import hashlib
import logging
import os
import pickle
import shutil
import time
from typing import Any, Dict, List, Optional, Type

from app.config import settings
from app.models.models import PickleDataset

logger = logging.getLogger(__name__)


class PickleService:
    def __init__(self, redis_client=None) -> None:
        self._redis = redis_client
        self._cache_prefix = "pickle:"
        os.makedirs(settings.PICKLE_DIR, exist_ok=True)

    def save_pickle(self, name: str, data: Any, compress: bool = True) -> PickleDataset:
        file_path = os.path.join(settings.PICKLE_DIR, f"{name}.pkl")
        tmp_path = file_path + ".tmp"
        try:
            serialized = pickle.dumps(data, protocol=pickle.HIGHEST_PROTOCOL)
            uncompressed_size = len(serialized) / (1024 * 1024)

            if compress:
                compressed = gzip.compress(serialized)
                final_path = file_path + ".gz"
                with open(tmp_path, "wb") as f:
                    f.write(compressed)
            else:
                final_path = file_path
                with open(tmp_path, "wb") as f:
                    f.write(serialized)

            shutil.move(tmp_path, final_path)
            checksum = self._compute_checksum(final_path)
            compressed_size = os.path.getsize(final_path) / (1024 * 1024)

            metadata = PickleDataset(
                name=name,
                file_path=final_path,
                record_count=len(data) if isinstance(data, list) else 0,
                compressed_size_mb=round(compressed_size, 2),
                uncompressed_size_mb=round(uncompressed_size, 2),
                created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                checksum=checksum,
                version=1,
            )
            logger.info("Saved pickle %s (%d records, %.2f MB)", name, metadata.record_count, compressed_size)
            self._invalidate_cache(name)
            return metadata
        except Exception:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            logger.exception("Failed to save pickle %s", name)
            raise

    def load_pickle(self, name: str, use_cache: bool = True) -> Any:
        if use_cache and self._redis:
            cache_key = self._cache_prefix + name
            cached = self._redis.get(cache_key)
            if cached is not None:
                logger.debug("Pickle cache hit for %s", name)
                return pickle.loads(cached)

        gz_path = os.path.join(settings.PICKLE_DIR, f"{name}.pkl.gz")
        pkl_path = os.path.join(settings.PICKLE_DIR, f"{name}.pkl")

        if os.path.exists(gz_path):
            with gzip.open(gz_path, "rb") as f:
                data = pickle.load(f)
        elif os.path.exists(pkl_path):
            with open(pkl_path, "rb") as f:
                data = pickle.load(f)
        else:
            raise FileNotFoundError(f"Pickle file not found: {name}")

        if use_cache and self._redis:
            try:
                cache_key = self._cache_prefix + name
                self._redis.setex(cache_key, settings.CACHE_TTL_SECONDS, pickle.dumps(data))
            except Exception as exc:
                logger.warning("Failed to cache pickle %s: %s", name, exc)

        return data

    def delete_pickle(self, name: str) -> None:
        for ext in (".pkl.gz", ".pkl"):
            path = os.path.join(settings.PICKLE_DIR, f"{name}{ext}")
            if os.path.exists(path):
                os.remove(path)
                logger.info("Deleted pickle %s", path)
        self._invalidate_cache(name)

    def list_pickles(self) -> List[PickleDataset]:
        results: List[PickleDataset] = []
        seen: set = set()
        for fname in os.listdir(settings.PICKLE_DIR):
            name, ext = os.path.splitext(fname)
            if ext == ".gz":
                name = os.path.splitext(name)[0]
            if name in seen or ext not in (".pkl", ".gz"):
                continue
            seen.add(name)
            path = os.path.join(settings.PICKLE_DIR, fname)
            try:
                data = self.load_pickle(name, use_cache=False)
                count = len(data) if isinstance(data, list) else 0
                results.append(PickleDataset(
                    name=name,
                    file_path=path,
                    record_count=count,
                    compressed_size_mb=round(os.path.getsize(path) / (1024 * 1024), 2),
                    uncompressed_size_mb=0.0,
                    created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(path))),
                    checksum=self._compute_checksum(path),
                    version=1,
                ))
            except Exception as exc:
                logger.warning("Could not load pickle %s: %s", name, exc)
        return results

    def get_pickle_stats(self, name: str) -> dict:
        gz_path = os.path.join(settings.PICKLE_DIR, f"{name}.pkl.gz")
        pkl_path = os.path.join(settings.PICKLE_DIR, f"{name}.pkl")
        path = gz_path if os.path.exists(gz_path) else pkl_path

        if not os.path.exists(path):
            raise FileNotFoundError(f"Pickle {name} not found")

        data = self.load_pickle(name, use_cache=False)
        import sys
        memory_bytes = sys.getsizeof(data)
        return {
            "name": name,
            "file_path": path,
            "file_size_mb": round(os.path.getsize(path) / (1024 * 1024), 2),
            "record_count": len(data) if isinstance(data, list) else 0,
            "memory_usage_mb": round(memory_bytes / (1024 * 1024), 2),
            "compressed": path.endswith(".gz"),
        }

    def compress_pickle(self, file_path: str) -> str:
        if file_path.endswith(".gz"):
            logger.info("Already compressed: %s", file_path)
            return file_path
        out_path = file_path + ".gz"
        with open(file_path, "rb") as f_in:
            with gzip.open(out_path, "wb", compresslevel=9) as f_out:
                shutil.copyfileobj(f_in, f_out)
        os.remove(file_path)
        logger.info("Compressed %s -> %s", file_path, out_path)
        return out_path

    def validate_pickle(self, data: Any, expected_type: Type) -> bool:
        if not isinstance(data, expected_type):
            logger.error("Type mismatch: expected %s, got %s", expected_type, type(data))
            return False
        if isinstance(data, (list, dict, str)) and not data:
            logger.error("Data is empty")
            return False
        return True

    def load_all_to_memory(self) -> Dict[str, Any]:
        store: Dict[str, Any] = {}
        for fname in os.listdir(settings.PICKLE_DIR):
            name, ext = os.path.splitext(fname)
            if ext == ".gz":
                name = os.path.splitext(name)[0]
            if name in store:
                continue
            try:
                store[name] = self.load_pickle(name, use_cache=False)
                logger.info("Loaded %s into memory (%d records)", name,
                            len(store[name]) if isinstance(store[name], list) else 0)
            except Exception as exc:
                logger.warning("Could not load %s: %s", name, exc)
        return store

    def get_pickle_checksum(self, name: str) -> str:
        gz_path = os.path.join(settings.PICKLE_DIR, f"{name}.pkl.gz")
        pkl_path = os.path.join(settings.PICKLE_DIR, f"{name}.pkl")
        path = gz_path if os.path.exists(gz_path) else pkl_path
        if not os.path.exists(path):
            raise FileNotFoundError(f"Pickle {name} not found")
        return self._compute_checksum(path)

    def get_pickle_info(self, name: str) -> dict:
        data = self.load_pickle(name, use_cache=False)
        info = {
            "name": name,
            "record_count": len(data) if isinstance(data, list) else 0,
            "version": 1,
            "schema": [],
        }
        if isinstance(data, list) and data:
            first = data[0]
            if isinstance(first, dict):
                info["schema"] = list(first.keys())
            elif hasattr(first, "model_dump"):
                info["schema"] = list(first.model_dump().keys())
        return info

    def _compute_checksum(self, file_path: str) -> str:
        h = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    def _invalidate_cache(self, name: str) -> None:
        if self._redis:
            try:
                self._redis.delete(self._cache_prefix + name)
            except Exception as exc:
                logger.warning("Cache invalidation error for %s: %s", name, exc)
