import asyncio
from collections import deque
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AIRequest:
    id: str
    payload: dict
    callback: asyncio.Future = field(default_factory=asyncio.Future)


class AIInferenceQueue:
    def __init__(self, max_batch_size: int = 32, max_wait_ms: int = 100):
        self.queue: deque[AIRequest] = deque()
        self.max_batch_size = max_batch_size
        self.max_wait_ms = max_wait_ms / 1000
        self._processor_task: asyncio.Task | None = None
        self.running = False

    async def start(self, processor_fn):
        self.running = True
        self._processor_task = asyncio.create_task(self._process_loop(processor_fn))

    async def stop(self):
        self.running = False
        if self._processor_task:
            self._processor_task.cancel()

    async def enqueue(self, payload: dict) -> Any:
        request = AIRequest(id=str(id(payload)), payload=payload)
        self.queue.append(request)
        return await request.callback

    async def _process_loop(self, processor_fn):
        while self.running:
            if not self.queue:
                await asyncio.sleep(0.01)
                continue
            batch = []
            while self.queue and len(batch) < self.max_batch_size:
                batch.append(self.queue.popleft())
            await asyncio.sleep(self.max_wait_ms)
            try:
                results = await processor_fn([r.payload for r in batch])
                for req, result in zip(batch, results):
                    if not req.callback.done():
                        req.callback.set_result(result)
            except Exception as e:
                for req in batch:
                    if not req.callback.done():
                        req.callback.set_exception(e)


ai_queue = AIInferenceQueue()
