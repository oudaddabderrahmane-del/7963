import time
from typing import Any


class RealtimeAnalyticsService:
    def __init__(self, redis_client: Any) -> None:
        self.redis = redis_client
        self._prefix_viewers = "analytics:viewers"
        self._prefix_events = "analytics:events"
        self._prefix_heartbeat = "analytics:heartbeat"
        self._prefix_stream = "analytics:stream"

    async def track_event(self, event_type: str, user_id: str, video_id: str, metadata: dict[str, Any] | None = None) -> None:
        pipe = self.redis.pipeline()
        now = int(time.time())
        key = f"{self._prefix_events}:{video_id}:{event_type}"
        pipe.zadd(key, {f"{user_id}:{now}": now})
        pipe.expire(key, 3600)
        counter_key = f"{self._prefix_events}:count:{video_id}:{event_type}"
        pipe.incr(counter_key)
        pipe.expire(counter_key, 3600)
        if video_id:
            viewer_key = f"{self._prefix_viewers}:{video_id}"
            pipe.sadd(viewer_key, user_id)
            pipe.expire(viewer_key, 3600)
        await pipe.execute()

    async def get_viewer_count(self, video_id: str) -> int:
        key = f"{self._prefix_viewers}:{video_id}"
        count = await self.redis.scard(key)
        return count if count is not None else 0

    async def get_likes_per_minute(self, video_id: str) -> float:
        return await self._events_per_minute(video_id, "like")

    async def get_comments_per_minute(self, video_id: str) -> float:
        return await self._events_per_minute(video_id, "comment")

    async def get_stream_health(self, stream_id: str) -> dict[str, Any]:
        key = f"{self._prefix_stream}:{stream_id}:health"
        data = await self.redis.hgetall(key)
        if not data:
            return {"stream_id": stream_id, "health_score": 1.0, "bitrate": 0, "dropped_frames": 0, "latency_ms": 0}
        return {
            "stream_id": stream_id,
            "health_score": float(data.get(b"health_score", data.get("health_score", 1.0))),
            "bitrate": float(data.get(b"bitrate", data.get("bitrate", 0))),
            "dropped_frames": int(data.get(b"dropped_frames", data.get("dropped_frames", 0))),
            "latency_ms": int(data.get(b"latency_ms", data.get("latency_ms", 0))),
        }

    async def record_watch_heartbeat(self, video_id: str, user_id: str) -> None:
        key = f"{self._prefix_heartbeat}:{video_id}:{user_id}"
        await self.redis.setex(key, 30, int(time.time()))

    async def get_active_viewers(self, video_id: str) -> int:
        pattern = f"{self._prefix_heartbeat}:{video_id}:*"
        cursor = 0
        count = 0
        while True:
            cursor, keys = await self.redis.scan(cursor=cursor, match=pattern, count=100)
            count += len(keys)
            if cursor == 0:
                break
        return count

    async def _events_per_minute(self, video_id: str, event_type: str) -> float:
        key = f"{self._prefix_events}:{video_id}:{event_type}"
        now = int(time.time())
        one_min_ago = now - 60
        count = await self.redis.zcount(key, one_min_ago, now)
        return count if count is not None else 0.0
