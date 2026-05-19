import asyncio
import hashlib
import json
import logging
import orjson
import msgpack
import pickle
import time
import zlib
from typing import (Any, Callable, Dict, List, Optional, Set,
                    Tuple, TypeVar, Union)
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum

import redis.asyncio as aioredis
from redis.asyncio import Redis
from redis.asyncio.connection import ConnectionPool
from redis.asyncio.sentinel import Sentinel
from redis.backoff import ExponentialBackoff
from redis.retry import Retry
from redis.exceptions import (ConnectionError, TimeoutError,
                              BusyLoadingError, ReadOnlyError)

from app.config import settings, SerializationFormat, CompressionEnum

logger = logging.getLogger("7963.redis_manager")

T = TypeVar("T")


class SerializerType(Enum):
    ORJSON = "orjson"
    MSGPACK = "msgpack"
    PICKLE = "pickle"
    JSON = "json"


class RedisSerialization:
    @staticmethod
    def serialize(value: Any, fmt: SerializerType = SerializerType.ORJSON) -> bytes:
        if fmt == SerializerType.ORJSON:
            return orjson.dumps(value, default=str)
        elif fmt == SerializerType.MSGPACK:
            return msgpack.dumps(value, default=str)
        elif fmt == SerializerType.PICKLE:
            return pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
        else:
            return json.dumps(value, default=str).encode()

    @staticmethod
    def deserialize(data: bytes, fmt: SerializerType = SerializerType.ORJSON) -> Any:
        if fmt == SerializerType.ORJSON:
            return orjson.loads(data)
        elif fmt == SerializerType.MSGPACK:
            return msgpack.loads(data)
        elif fmt == SerializerType.PICKLE:
            return pickle.loads(data)
        else:
            return json.loads(data.decode())


class CompressedRedisSerialization(RedisSerialization):
    @staticmethod
    def serialize(value: Any, fmt: SerializerType = SerializerType.ORJSON) -> bytes:
        raw = RedisSerialization.serialize(value, fmt)
        return zlib.compress(raw, level=settings.compression_level)

    @staticmethod
    def deserialize(data: bytes, fmt: SerializerType = SerializerType.ORJSON) -> Any:
        raw = zlib.decompress(data)
        return RedisSerialization.deserialize(raw, fmt)


class CircuitBreakerState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass
class CircuitBreaker:
    failure_threshold: int = 5
    recovery_timeout: float = 30.0
    half_open_max_requests: int = 3
    _state: CircuitBreakerState = CircuitBreakerState.CLOSED
    _failure_count: int = 0
    _last_failure_time: float = 0.0
    _half_open_requests: int = 0
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def call(self, func: Callable, *args, **kwargs) -> Any:
        async with self._lock:
            if self._state == CircuitBreakerState.OPEN:
                if time.time() - self._last_failure_time > self.recovery_timeout:
                    self._state = CircuitBreakerState.HALF_OPEN
                    self._half_open_requests = 0
                else:
                    raise Exception("Circuit breaker is OPEN")

            if self._state == CircuitBreakerState.HALF_OPEN:
                if self._half_open_requests >= self.half_open_max_requests:
                    raise Exception("Circuit breaker is HALF_OPEN, max requests reached")

        try:
            result = await func(*args, **kwargs)
            async with self._lock:
                if self._state == CircuitBreakerState.HALF_OPEN:
                    self._state = CircuitBreakerState.CLOSED
                    self._failure_count = 0
                self._half_open_requests = 0
            return result
        except Exception as e:
            async with self._lock:
                self._failure_count += 1
                self._last_failure_time = time.time()
                if self._failure_count >= self.failure_threshold:
                    self._state = CircuitBreakerState.OPEN
                if self._state == CircuitBreakerState.HALF_OPEN:
                    self._state = CircuitBreakerState.OPEN
            raise e


class CacheLevel(Enum):
    L1_MEMORY = 1
    L2_REDIS = 2
    L3_DISK = 3


@dataclass
class CacheEntry:
    value: Any
    created_at: float
    expires_at: float
    access_count: int = 0
    size_bytes: int = 0


class MemoryCacheL1:
    def __init__(self, max_size: int = 10000, ttl: int = 60):
        self._cache: Dict[str, CacheEntry] = {}
        self._max_size = max_size
        self._default_ttl = ttl
        self._lock = asyncio.Lock()
        self._stats = {"hits": 0, "misses": 0, "evictions": 0}

    async def get(self, key: str) -> Optional[Any]:
        async with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                self._stats["misses"] += 1
                return None
            if time.time() > entry.expires_at:
                del self._cache[key]
                self._stats["misses"] += 1
                return None
            entry.access_count += 1
            entry.created_at = time.time()
            self._stats["hits"] += 1
            return entry.value

    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        async with self._lock:
            if len(self._cache) >= self._max_size:
                self._evict()
            self._cache[key] = CacheEntry(
                value=value,
                created_at=time.time(),
                expires_at=time.time() + (ttl or self._default_ttl),
                size_bytes=len(str(value))
            )

    def _evict(self):
        if not self._cache:
            return
        lfu_key = min(self._cache.keys(),
                      key=lambda k: self._cache[k].access_count)
        del self._cache[lfu_key]
        self._stats["evictions"] += 1

    async def delete(self, key: str):
        async with self._lock:
            self._cache.pop(key, None)

    async def clear(self):
        async with self._lock:
            self._cache.clear()

    @property
    def size(self):
        return len(self._cache)


class RedisManager:
    def __init__(self):
        self._pool: Optional[ConnectionPool] = None
        self._redis: Optional[Redis] = None
        self._l1_cache = MemoryCacheL1(
            max_size=settings.pickle_memory_cache_size,
            ttl=settings.redis_ttl_api_cache
        )
        self._serializer = CompressedRedisSerialization()
        self._serialization_fmt = self._resolve_serializer()
        self._circuit_breaker = CircuitBreaker(
            failure_threshold=5,
            recovery_timeout=30.0
        )
        self._pubsub: Optional[aioredis.client.PubSub] = None
        self._listeners: Dict[str, List[Callable]] = defaultdict(list)
        self._health_check_task: Optional[asyncio.Task] = None
        self._stats = {
            "hits": 0, "misses": 0, "l1_hits": 0,
            "l2_hits": 0, "errors": 0, "bytes_written": 0
        }

    def _resolve_serializer(self) -> SerializerType:
        mapping = {
            SerializationFormat.orjson: SerializerType.ORJSON,
            SerializationFormat.msgpack: SerializerType.MSGPACK,
            SerializationFormat.pickle: SerializerType.PICKLE,
        }
        return mapping.get(settings.serialization_format, SerializerType.ORJSON)

    async def initialize(self):
        retry = Retry(ExponentialBackoff(cap=10, base=1), 3)
        self._pool = ConnectionPool.from_url(
            url=settings.redis_dsn,
            max_connections=settings.redis_max_connections,
            socket_timeout=settings.redis_socket_timeout,
            socket_connect_timeout=settings.redis_socket_connect_timeout,
            retry_on_timeout=settings.redis_retry_on_timeout,
            health_check_interval=settings.redis_health_check_interval,
            retry=retry,
            decode_responses=False,
        )
        self._redis = Redis(connection_pool=self._pool)
        await self._redis.ping()
        logger.info("Redis connection established")
        self._health_check_task = asyncio.create_task(self._health_check_loop())

    async def _health_check_loop(self):
        while True:
            await asyncio.sleep(settings.redis_health_check_interval)
            try:
                await self._redis.ping()
            except Exception as e:
                logger.error(f"Redis health check failed: {e}")
                try:
                    await self.reconnect()
                except Exception as re:
                    logger.error(f"Redis reconnect failed: {re}")

    async def reconnect(self):
        if self._pool:
            await self._pool.disconnect()
        await self.initialize()

    async def shutdown(self):
        if self._health_check_task:
            self._health_check_task.cancel()
        if self._pubsub:
            await self._pubsub.unsubscribe()
        if self._pool:
            await self._pool.disconnect()
        await self._l1_cache.clear()

    def _build_key(self, prefix: str, identifier: str,
                   suffix: Optional[str] = None) -> str:
        parts = [prefix, identifier]
        if suffix:
            parts.append(suffix)
        key = ":".join(parts)
        if len(key) > 200:
            key = f"{prefix}:{hashlib.md5(key.encode()).hexdigest()}"
        return key

    async def get(self, prefix: str, identifier: str,
                  use_l1: bool = True,
                  suffix: Optional[str] = None) -> Optional[Any]:
        key = self._build_key(prefix, identifier, suffix)

        if use_l1:
            l1_result = await self._l1_cache.get(key)
            if l1_result is not None:
                self._stats["l1_hits"] += 1
                self._stats["hits"] += 1
                return l1_result

        try:
            result = await self._circuit_breaker.call(
                self._redis.get, key
            )
            if result is not None:
                value = self._serializer.deserialize(result, self._serialization_fmt)
                if use_l1:
                    await self._l1_cache.set(key, value)
                self._stats["l2_hits"] += 1
                self._stats["hits"] += 1
                return value
        except Exception as e:
            self._stats["errors"] += 1
            logger.warning(f"Redis get error {key}: {e}")

        self._stats["misses"] += 1
        return None

    async def set(self, prefix: str, identifier: str, value: Any,
                  ttl: Optional[int] = None,
                  use_l1: bool = True,
                  suffix: Optional[str] = None):
        key = self._build_key(prefix, identifier, suffix)
        ttl = ttl or settings.redis_ttl_api_cache

        try:
            serialized = self._serializer.serialize(value, self._serialization_fmt)
            await self._circuit_breaker.call(
                self._redis.setex, key, ttl, serialized
            )
            self._stats["bytes_written"] += len(serialized)
            if use_l1:
                await self._l1_cache.set(key, value, ttl)
        except Exception as e:
            self._stats["errors"] += 1
            logger.warning(f"Redis set error {key}: {e}")

    async def delete(self, prefix: str, identifier: str,
                     suffix: Optional[str] = None):
        key = self._build_key(prefix, identifier, suffix)
        await self._l1_cache.delete(key)
        try:
            await self._redis.delete(key)
        except Exception as e:
            logger.warning(f"Redis delete error {key}: {e}")

    async def delete_pattern(self, pattern: str):
        cursor = 0
        while True:
            cursor, keys = await self._redis.scan(
                cursor=cursor, match=pattern, count=1000
            )
            if keys:
                await self._redis.delete(*keys)
            if cursor == 0:
                break

    async def exists(self, prefix: str, identifier: str,
                     suffix: Optional[str] = None) -> bool:
        key = self._build_key(prefix, identifier, suffix)
        try:
            return await self._redis.exists(key) > 0
        except Exception:
            return False

    async def increment(self, prefix: str, identifier: str,
                        amount: int = 1,
                        ttl: Optional[int] = None) -> int:
        key = self._build_key(prefix, identifier)
        try:
            val = await self._redis.incrby(key, amount)
            if ttl:
                await self._redis.expire(key, ttl)
            return val
        except Exception as e:
            self._stats["errors"] += 1
            logger.warning(f"Redis increment error: {e}")
            return 0

    async def add_to_set(self, prefix: str, identifier: str,
                          value: Any,
                          ttl: Optional[int] = None):
        key = self._build_key(prefix, identifier)
        try:
            serialized = self._serializer.serialize(value, self._serialization_fmt)
            await self._redis.sadd(key, serialized)
            if ttl:
                await self._redis.expire(key, ttl)
        except Exception as e:
            logger.warning(f"Redis sadd error: {e}")

    async def get_set_members(self, prefix: str, identifier: str) -> List[Any]:
        key = self._build_key(prefix, identifier)
        try:
            members = await self._redis.smembers(key)
            return [
                self._serializer.deserialize(m, self._serialization_fmt)
                for m in members
            ]
        except Exception as e:
            logger.warning(f"Redis smembers error: {e}")
            return []

    async def add_to_sorted_set(self, prefix: str, identifier: str,
                                 value: Any, score: float,
                                 ttl: Optional[int] = None):
        key = self._build_key(prefix, identifier)
        try:
            serialized = self._serializer.serialize(value, self._serialization_fmt)
            await self._redis.zadd(key, {serialized: score})
            if ttl:
                await self._redis.expire(key, ttl)
        except Exception as e:
            logger.warning(f"Redis zadd error: {e}")

    async def get_sorted_set_range(self, prefix: str, identifier: str,
                                    start: int = 0, end: int = -1,
                                    desc: bool = True,
                                    withscores: bool = False) -> List[Any]:
        key = self._build_key(prefix, identifier)
        try:
            if desc:
                results = await self._redis.zrevrange(
                    key, start, end, withscores=withscores
                )
            else:
                results = await self._redis.zrange(
                    key, start, end, withscores=withscores
                )
            if withscores:
                return [
                    (self._serializer.deserialize(r, self._serialization_fmt), s)
                    for r, s in results
                ]
            return [
                self._serializer.deserialize(r, self._serialization_fmt)
                for r in results
            ]
        except Exception as e:
            logger.warning(f"Redis zrange error: {e}")
            return []

    async def get_or_compute(self, prefix: str, identifier: str,
                              compute_func: Callable[[], Any],
                              ttl: Optional[int] = None,
                              use_l1: bool = True) -> Any:
        cached = await self.get(prefix, identifier, use_l1=use_l1)
        if cached is not None:
            return cached

        value = await compute_func()
        if value is not None:
            await self.set(prefix, identifier, value, ttl, use_l1=use_l1)
        return value

    async def mget(self, prefix: str, identifiers: List[str]) -> Dict[str, Any]:
        keys = [self._build_key(prefix, i) for i in identifiers]
        try:
            results = await self._redis.mget(keys)
            output = {}
            for ident, result in zip(identifiers, results):
                if result is not None:
                    output[ident] = self._serializer.deserialize(
                        result, self._serialization_fmt
                    )
            return output
        except Exception as e:
            logger.warning(f"Redis mget error: {e}")
            return {}

    async def mset(self, prefix: str, mapping: Dict[str, Any],
                    ttl: Optional[int] = None):
        ttl = ttl or settings.redis_ttl_api_cache
        pipe = self._redis.pipeline()
        for ident, value in mapping.items():
            key = self._build_key(prefix, ident)
            serialized = self._serializer.serialize(value, self._serialization_fmt)
            pipe.setex(key, ttl, serialized)
        try:
            await pipe.execute()
        except Exception as e:
            logger.warning(f"Redis mset error: {e}")

    async def publish(self, channel: str, message: Any):
        try:
            serialized = self._serializer.serialize(message, self._serialization_fmt)
            await self._redis.publish(channel, serialized)
        except Exception as e:
            logger.warning(f"Redis publish error: {e}")

    async def subscribe(self, channel: str, callback: Callable):
        if not self._pubsub:
            self._pubsub = self._redis.pubsub()
        self._listeners[channel].append(callback)
        await self._pubsub.subscribe(channel)

        async def listener():
            while True:
                try:
                    message = await self._pubsub.get_message(
                        timeout=1.0, ignore_subscribe_messages=True
                    )
                    if message:
                        data = self._serializer.deserialize(
                            message["data"], self._serialization_fmt
                        )
                        for cb in self._listeners.get(channel, []):
                            try:
                                if asyncio.iscoroutinefunction(cb):
                                    await cb(data)
                                else:
                                    cb(data)
                            except Exception as e:
                                logger.error(f"Pubsub callback error: {e}")
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    logger.error(f"Pubsub listener error: {e}")
                    await asyncio.sleep(1)

        asyncio.create_task(listener())

    async def rate_limit_check(self, key: str,
                                max_requests: Optional[int] = None,
                                window: Optional[int] = None) -> Tuple[bool, int]:
        max_r = max_requests or settings.rate_limit_requests
        win = window or settings.rate_limit_window
        current = int(time.time())
        window_key = f"ratelimit:{key}:{current // win}"

        try:
            count = await self._redis.incr(window_key)
            if count == 1:
                await self._redis.expire(window_key, win + 1)
            return count <= max_r, count
        except Exception as e:
            logger.warning(f"Rate limit error: {e}")
            return True, 0

    async def acquire_lock(self, lock_name: str,
                            timeout: int = 10,
                            block: bool = True,
                            retry_delay: float = 0.1) -> bool:
        lock_key = f"lock:{lock_name}"
        identifier = hashlib.md5(
            f"{lock_name}:{time.time()}".encode()
        ).hexdigest()

        while True:
            acquired = await self._redis.setnx(lock_key, identifier)
            if acquired:
                await self._redis.expire(lock_key, timeout)
                return True
            if not block:
                return False
            await asyncio.sleep(retry_delay)

    async def release_lock(self, lock_name: str, identifier: str):
        lock_key = f"lock:{lock_name}"
        try:
            val = await self._redis.get(lock_key)
            if val and val.decode() == identifier:
                await self._redis.delete(lock_key)
        except Exception:
            pass

    async def get_stats(self) -> Dict[str, Any]:
        try:
            info = await self._redis.info()
            return {
                **self._stats,
                "l1_size": self._l1_cache.size,
                "redis_version": info.get("redis_version", ""),
                "used_memory": info.get("used_memory_human", ""),
                "connected_clients": info.get("connected_clients", 0),
                "total_commands_processed": info.get("total_commands_processed", 0),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0),
                "hit_ratio": self._stats["hits"] / max(
                    self._stats["hits"] + self._stats["misses"], 1
                ),
            }
        except Exception as e:
            return {**self._stats, "error": str(e)}

    async def flush_all(self):
        await self._l1_cache.clear()
        try:
            await self._redis.flushdb()
        except Exception as e:
            logger.error(f"Redis flush error: {e}")


redis_manager = RedisManager()
