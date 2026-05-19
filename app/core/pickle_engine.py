import os
import io
import mmap
import pickle
import time
import hashlib
import lz4.frame
import zstandard as zstd
import gzip
from pathlib import Path
from typing import (Any, Callable, Dict, Generic, List, Optional,
                    Set, Tuple, TypeVar, Union)
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import asyncio
import logging
import heapq

from app.config import settings, CompressionEnum, PICKLE_CATEGORIES

logger = logging.getLogger("7963.pickle_engine")

T = TypeVar("T")


class LRUCache(Generic[T]):
    __slots__ = ("capacity", "_cache", "_lock")

    def __init__(self, capacity: int):
        self.capacity = capacity
        self._cache: OrderedDict[str, T] = OrderedDict()
        self._lock = threading.RLock()

    def get(self, key: str) -> Optional[T]:
        with self._lock:
            if key not in self._cache:
                return None
            self._cache.move_to_end(key)
            return self._cache[key]

    def set(self, key: str, value: T):
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = value
            if len(self._cache) > self.capacity:
                self._cache.popitem(last=False)

    def delete(self, key: str):
        with self._lock:
            self._cache.pop(key, None)

    def clear(self):
        with self._lock:
            self._cache.clear()

    def __len__(self):
        return len(self._cache)

    def __contains__(self, key: str):
        return key in self._cache

    def keys(self):
        with self._lock:
            return list(self._cache.keys())


class BloomFilter:
    def __init__(self, capacity: int = 10_000_000, fp_prob: float = 0.001):
        self.capacity = capacity
        self.fp_prob = fp_prob
        self.num_bits = self._optimal_bits(capacity, fp_prob)
        self.num_hashes = self._optimal_hashes(self.num_bits, capacity)
        self.bit_array = bytearray((self.num_bits + 7) // 8)
        self._lock = threading.RLock()

    @staticmethod
    def _optimal_bits(n: int, p: float) -> int:
        import math
        bits = -n * math.log(p) / (math.log(2) ** 2)
        return int(bits) + 1

    @staticmethod
    def _optimal_hashes(bits: int, n: int) -> int:
        import math
        k = (bits / n) * math.log(2)
        return max(1, int(k) + 1)

    def _hashes(self, item: str):
        h1 = int(hashlib.md5(item.encode()).hexdigest(), 16)
        h2 = int(hashlib.sha256(item.encode()).hexdigest(), 16)
        result = []
        for i in range(self.num_hashes):
            result.append((h1 + i * h2) % self.num_bits)
        return result

    def add(self, item: str):
        with self._lock:
            for bit in self._hashes(item):
                byte_idx = bit // 8
                bit_idx = bit % 8
                self.bit_array[byte_idx] |= (1 << bit_idx)

    def __contains__(self, item: str):
        for bit in self._hashes(item):
            byte_idx = bit // 8
            bit_idx = bit % 8
            if not (self.bit_array[byte_idx] & (1 << bit_idx)):
                return False
        return True

    def clear(self):
        with self._lock:
            self.bit_array = bytearray((self.num_bits + 7) // 8)


@dataclass
class PickleCacheEntry:
    key: str
    category: str
    file_path: str
    size_bytes: int
    created_at: float
    expires_at: float
    checksum: str
    compressed: bool
    compression_type: CompressionEnum
    access_count: int = 0
    last_accessed: float = 0.0


class PickleCompressor:
    @staticmethod
    def compress(data: bytes, method: CompressionEnum = CompressionEnum.lz4,
                 level: int = 3) -> bytes:
        if method == CompressionEnum.gzip:
            return gzip.compress(data, compresslevel=level)
        elif method == CompressionEnum.lz4:
            return lz4.frame.compress(data, compression_level=level)
        elif method == CompressionEnum.zstd:
            cctx = zstd.ZstdCompressor(level=level)
            return cctx.compress(data)
        return data

    @staticmethod
    def decompress(data: bytes, method: CompressionEnum) -> bytes:
        if method == CompressionEnum.gzip:
            return gzip.decompress(data)
        elif method == CompressionEnum.lz4:
            return lz4.frame.decompress(data)
        elif method == CompressionEnum.zstd:
            dctx = zstd.ZstdDecompressor()
            return dctx.decompress(data)
        return data


class PickleSerializer:
    @staticmethod
    def serialize(obj: Any, protocol: int = pickle.HIGHEST_PROTOCOL) -> bytes:
        return pickle.dumps(obj, protocol=protocol)

    @staticmethod
    def deserialize(data: bytes) -> Any:
        return pickle.loads(data)

    @staticmethod
    def serialize_file(obj: Any, filepath: str,
                       compression: CompressionEnum = CompressionEnum.lz4,
                       protocol: int = pickle.HIGHEST_PROTOCOL) -> Tuple[int, str]:
        raw_data = pickle.dumps(obj, protocol=protocol)
        compressed = PickleCompressor.compress(raw_data, compression)
        checksum = hashlib.sha256(compressed).hexdigest()
        with open(filepath, "wb") as f:
            f.write(compressed)
        return len(compressed), checksum

    @staticmethod
    def deserialize_file(filepath: str,
                         compression: CompressionEnum = CompressionEnum.lz4) -> Any:
        with open(filepath, "rb") as f:
            compressed = f.read()
        raw_data = PickleCompressor.decompress(compressed, compression)
        return pickle.loads(raw_data)

    @staticmethod
    def serialize_mmap(obj: Any, filepath: str,
                       compression: CompressionEnum = CompressionEnum.lz4) -> Any:
        raw_data = pickle.dumps(obj, protocol=pickle.HIGHEST_PROTOCOL)
        compressed = PickleCompressor.compress(raw_data, compression)
        with open(filepath, "wb") as f:
            f.write(compressed)
        with open(filepath, "r+b") as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                raw = PickleCompressor.decompress(mm, compression)
                return pickle.loads(raw)


class PickleDataEngine:
    def __init__(self):
        self.cache_dir = settings.pickle_cache_path
        self.memory_cache: Dict[str, LRUCache[Any]] = {
            cat: LRUCache(settings.pickle_memory_cache_size // len(PICKLE_CATEGORIES))
            for cat in PICKLE_CATEGORIES
        }
        self.bloom_filters: Dict[str, BloomFilter] = {
            cat: BloomFilter(
                capacity=settings.pickle_bloom_filter_capacity,
                fp_prob=settings.pickle_bloom_filter_fp_prob
            ) for cat in PICKLE_CATEGORIES
        }
        self.entries: Dict[str, Dict[str, PickleCacheEntry]] = {
            cat: {} for cat in PICKLE_CATEGORIES
        }
        self._lock = threading.RLock()
        self._write_lock = defaultdict(threading.Lock)
        self._executor = ThreadPoolExecutor(
            max_workers=settings.pipeline_max_workers,
            thread_name_prefix="pickle"
        )
        self._refresh_task: Optional[asyncio.Task] = None
        self._stats: Dict[str, Any] = {
            "hits": 0, "misses": 0, "writes": 0,
            "evictions": 0, "bytes_written": 0, "bytes_read": 0
        }
        os.makedirs(self.cache_dir, exist_ok=True)

    async def initialize(self):
        if settings.pickle_preload_on_startup:
            await self.preload_all()
        self._start_auto_refresh()

    def _start_auto_refresh(self):
        async def _refresh_loop():
            while True:
                await asyncio.sleep(settings.pickle_auto_refresh_interval)
                try:
                    await self.refresh_expired()
                except Exception as e:
                    logger.error(f"Pickle refresh error: {e}")
        self._refresh_task = asyncio.create_task(_refresh_loop())

    async def shutdown(self):
        if self._refresh_task:
            self._refresh_task.cancel()
        self._executor.shutdown(wait=True)
        await self.flush_all()

    def _category_path(self, category: str) -> str:
        path = os.path.join(self.cache_dir, category)
        os.makedirs(path, exist_ok=True)
        return path

    def _key_to_path(self, category: str, key: str) -> str:
        hashed = hashlib.md5(key.encode()).hexdigest()
        subdir = hashed[:2]
        cat_path = self._category_path(category)
        sub_path = os.path.join(cat_path, subdir)
        os.makedirs(sub_path, exist_ok=True)
        return os.path.join(sub_path, f"{hashed}.pkl")

    def get(self, category: str, key: str) -> Optional[Any]:
        lru = self.memory_cache.get(category)
        if lru:
            cached = lru.get(key)
            if cached is not None:
                self._stats["hits"] += 1
                return cached

        bloom = self.bloom_filters.get(category)
        if bloom and key not in bloom:
            self._stats["misses"] += 1
            return None

        entry = self.entries.get(category, {}).get(key)
        if entry:
            if time.time() > entry.expires_at:
                self._stats["misses"] += 1
                return None
            try:
                loop = asyncio.get_event_loop()
                future = loop.run_in_executor(
                    self._executor,
                    self._load_from_disk,
                    entry.file_path,
                    entry.compression_type
                )
                data = future.result() if asyncio.iscoroutine(future) else future
                lru.set(key, data) if lru else None
                entry.access_count += 1
                entry.last_accessed = time.time()
                self._stats["hits"] += 1
                return data
            except Exception as e:
                logger.error(f"Pickle load error {key}: {e}")
                self._stats["misses"] += 1
                return None

        self._stats["misses"] += 1
        return None

    def _load_from_disk(self, filepath: str,
                        compression: CompressionEnum) -> Any:
        return PickleSerializer.deserialize_file(filepath, compression)

    async def get_async(self, category: str, key: str) -> Optional[Any]:
        return await asyncio.get_event_loop().run_in_executor(
            self._executor, self.get, category, key
        )

    def set(self, category: str, key: str, value: Any,
            ttl: Optional[int] = None, force: bool = False):
        filepath = self._key_to_path(category, key)
        expires_at = time.time() + (ttl or settings.pickle_auto_refresh_interval)

        try:
            size, checksum = PickleSerializer.serialize_file(
                value, filepath,
                compression=settings.pickle_compression
            )
        except Exception as e:
            logger.error(f"Pickle serialize error {key}: {e}")
            return

        entry = PickleCacheEntry(
            key=key,
            category=category,
            file_path=filepath,
            size_bytes=size,
            created_at=time.time(),
            expires_at=expires_at,
            checksum=checksum,
            compressed=True,
            compression_type=settings.pickle_compression,
        )

        with self._lock:
            self.entries[category][key] = entry
            lru = self.memory_cache.get(category)
            if lru:
                lru.set(key, value)
            self.bloom_filters[category].add(key)
            self._stats["writes"] += 1
            self._stats["bytes_written"] += size

    async def set_async(self, category: str, key: str, value: Any,
                        ttl: Optional[int] = None):
        await asyncio.get_event_loop().run_in_executor(
            self._executor, self.set, category, key, value, ttl
        )

    def bulk_set(self, category: str, items: Dict[str, Any],
                 ttl: Optional[int] = None):
        for key, value in items.items():
            self.set(category, key, value, ttl)

    async def bulk_set_async(self, category: str, items: Dict[str, Any],
                             ttl: Optional[int] = None):
        loop = asyncio.get_event_loop()
        tasks = []
        for key, value in items.items():
            tasks.append(loop.run_in_executor(
                self._executor, self.set, category, key, value, ttl
            ))
        await asyncio.gather(*tasks)

    def delete(self, category: str, key: str):
        with self._lock:
            lru = self.memory_cache.get(category)
            if lru:
                lru.delete(key)
            entry = self.entries.get(category, {}).pop(key, None)
            if entry and os.path.exists(entry.file_path):
                try:
                    os.remove(entry.file_path)
                except OSError:
                    pass

    def invalidate_category(self, category: str):
        with self._lock:
            lru = self.memory_cache.get(category)
            if lru:
                lru.clear()
            cat_entries = self.entries.get(category, {})
            for key, entry in cat_entries.items():
                if os.path.exists(entry.file_path):
                    try:
                        os.remove(entry.file_path)
                    except OSError:
                        pass
            self.entries[category].clear()
            bloom = self.bloom_filters.get(category)
            if bloom:
                bloom.clear()

    async def preload_all(self):
        logger.info("Starting pickle cache preload...")
        start = time.time()
        tasks = []
        for category in PICKLE_CATEGORIES:
            tasks.append(self._preload_category(category))
        await asyncio.gather(*tasks)
        elapsed = time.time() - start
        logger.info(f"Pickle preload completed in {elapsed:.2f}s")

    async def _preload_category(self, category: str):
        cat_path = self._category_path(category)
        if not os.path.exists(cat_path):
            return
        count = 0
        for root, _, files in os.walk(cat_path):
            for fname in files:
                if fname.endswith(".pkl"):
                    filepath = os.path.join(root, fname)
                    key_hash = fname.replace(".pkl", "")
                    try:
                        entry = PickleCacheEntry(
                            key=key_hash,
                            category=category,
                            file_path=filepath,
                            size_bytes=os.path.getsize(filepath),
                            created_at=os.path.getctime(filepath),
                            expires_at=time.time() + settings.pickle_auto_refresh_interval,
                            checksum="",
                            compressed=True,
                            compression_type=settings.pickle_compression,
                        )
                        with self._lock:
                            self.entries[category][key_hash] = entry
                            self.bloom_filters[category].add(key_hash)
                        count += 1
                    except Exception:
                        continue
        logger.debug(f"Preloaded {count} entries for category '{category}'")

    async def refresh_expired(self):
        now = time.time()
        for category, cat_entries in self.entries.items():
            expired = [
                key for key, entry in cat_entries.items()
                if now > entry.expires_at
            ]
            for key in expired:
                self.delete(category, key)

    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            total_entries = sum(len(e) for e in self.entries.values())
            total_memory = sum(
                len(lru) for lru in self.memory_cache.values()
            )
            return {
                **self._stats,
                "total_entries": total_entries,
                "memory_cache_entries": total_memory,
                "hit_ratio": self._stats["hits"] / max(
                    self._stats["hits"] + self._stats["misses"], 1
                ),
            }

    def exists(self, category: str, key: str) -> bool:
        bloom = self.bloom_filters.get(category)
        if bloom and key not in bloom:
            return False
        return key in self.entries.get(category, {})

    async def flush_all(self):
        for category in PICKLE_CATEGORIES:
            self.invalidate_category(category)

    def warmup(self, category: str, keys: List[str],
               loader: Callable[[str], Any]):
        for key in keys:
            if not self.exists(category, key):
                try:
                    value = loader(key)
                    if value:
                        self.set(category, key, value)
                except Exception as e:
                    logger.error(f"Warmup error {key}: {e}")

    async def warmup_async(self, category: str, keys: List[str],
                           loader: Callable[[str], Any]):
        loop = asyncio.get_event_loop()
        tasks = []
        for key in keys:
            if not self.exists(category, key):
                tasks.append(loop.run_in_executor(
                    self._executor, self.warmup, category, [key], loader
                ))
        await asyncio.gather(*tasks)


pickle_engine = PickleDataEngine()
