import json
import asyncio
from typing import Callable
import redis.asyncio as aioredis


class EventBus:
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self._pub = None
        self._sub = None
        self._tasks = []

    async def _get_pub(self):
        if self._pub is None:
            self._pub = await aioredis.from_url(self.redis_url)
        return self._pub

    async def _get_sub(self):
        if self._sub is None:
            self._sub = await aioredis.from_url(self.redis_url)
        return self._sub

    async def publish(self, channel: str, event: dict):
        pub = await self._get_pub()
        await pub.publish(channel, json.dumps(event, default=str))

    async def subscribe(self, channel: str, callback: Callable):
        sub = await self._get_sub()
        async with sub.pubsub() as pubsub:
            await pubsub.subscribe(channel)
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    if asyncio.iscoroutinefunction(callback):
                        await callback(data)
                    else:
                        callback(data)

    def start_listener(self, channel: str, callback: Callable):
        task = asyncio.create_task(self.subscribe(channel, callback))
        self._tasks.append(task)
        return task

    async def close(self):
        if self._pub:
            await self._pub.close()
        if self._sub:
            await self._sub.close()
        for task in self._tasks:
            task.cancel()
