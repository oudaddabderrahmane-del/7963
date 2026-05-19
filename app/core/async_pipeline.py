import asyncio
import logging
import time
import traceback
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import (Any, Awaitable, Callable, Dict, Generic,
                    List, Optional, Set, Tuple, TypeVar, Union)
from collections import deque
from contextlib import asynccontextmanager
from functools import wraps
import heapq
import os
import signal

from app.config import settings

logger = logging.getLogger("7963.async_pipeline")

T = TypeVar("T")
R = TypeVar("R")


class Priority(Enum):
    CRITICAL = 0
    HIGH = 1
    MEDIUM = 2
    LOW = 3
    BACKGROUND = 4


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


@dataclass(order=True)
class PrioritizedTask:
    priority: int
    created_at: float
    task_id: str
    coro: Any = field(compare=False)


@dataclass
class PipelineTask(Generic[T, R]):
    id: str
    name: str
    input_data: T
    priority: Priority = Priority.MEDIUM
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[R] = None
    error: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    retries: int = 0
    max_retries: int = 3
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def duration(self) -> Optional[float]:
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None

    @property
    def is_expired(self, max_age: float = 3600) -> bool:
        return time.time() - self.created_at > max_age


class CircuitBreakerState(Enum):
    CLOSED = auto()
    OPEN = auto()
    HALF_OPEN = auto()


class AsyncPipeline:
    def __init__(self):
        self._queue: asyncio.PriorityQueue = asyncio.PriorityQueue(
            maxsize=settings.pipeline_queue_maxsize
        )
        self._tasks: Dict[str, PipelineTask] = {}
        self._workers: List[asyncio.Task] = []
        self._worker_count = settings.pipeline_max_workers
        self._running = False
        self._stats = {
            "enqueued": 0, "processed": 0, "failed": 0,
            "retries": 0, "avg_latency_ms": 0.0
        }
        self._total_latency: float = 0.0
        self._handlers: Dict[str, Callable] = {}
        self._circuit_breakers: Dict[str, CircuitBreakerState] = {}
        self._batch_queues: Dict[str, deque] = {}
        self._batch_tasks: Dict[str, asyncio.Task] = {}

    async def start(self):
        self._running = True
        self._workers = [
            asyncio.create_task(self._worker_loop(i))
            for i in range(self._worker_count)
        ]
        logger.info(f"Pipeline started with {self._worker_count} workers")

    async def stop(self):
        self._running = False
        for worker in self._workers:
            worker.cancel()
        await asyncio.gather(*self._workers, return_exceptions=True)
        logger.info("Pipeline stopped")

    def register_handler(self, task_type: str, handler: Callable):
        self._handlers[task_type] = handler

    async def enqueue(self, task_type: str, data: T,
                       priority: Priority = Priority.MEDIUM,
                       task_id: Optional[str] = None,
                       max_retries: int = 3,
                       metadata: Optional[Dict] = None) -> str:
        import uuid
        tid = task_id or f"{task_type}:{uuid.uuid4().hex[:12]}"
        task = PipelineTask(
            id=tid,
            name=task_type,
            input_data=data,
            priority=priority,
            max_retries=max_retries,
            metadata=metadata or {},
        )
        self._tasks[tid] = task
        priority_value = priority.value
        await self._queue.put(
            PrioritizedTask(priority_value, time.time(), tid, task)
        )
        self._stats["enqueued"] += 1
        return tid

    async def enqueue_batch(self, task_type: str, items: List[T],
                              priority: Priority = Priority.MEDIUM) -> List[str]:
        task_ids = []
        for item in items:
            tid = await self.enqueue(task_type, item, priority)
            task_ids.append(tid)
        return task_ids

    async def _worker_loop(self, worker_id: int):
        while self._running:
            try:
                prioritized = await asyncio.wait_for(
                    self._queue.get(), timeout=1.0
                )
            except asyncio.TimeoutError:
                continue

            task = prioritized.coro
            if task.status == TaskStatus.CANCELLED:
                self._queue.task_done()
                continue

            task.status = TaskStatus.RUNNING
            task.started_at = time.time()

            try:
                handler = self._handlers.get(task.name)
                if not handler:
                    raise ValueError(f"No handler for task type: {task.name}")

                breaker_state = self._circuit_breakers.get(task.name)
                if breaker_state == CircuitBreakerState.OPEN:
                    logger.warning(f"Circuit breaker open for {task.name}")
                    task.status = TaskStatus.FAILED
                    task.error = "Circuit breaker open"
                    self._stats["failed"] += 1
                    self._queue.task_done()
                    continue

                result = await handler(task.input_data)
                task.result = result
                task.status = TaskStatus.COMPLETED
                task.completed_at = time.time()
                latency = (task.completed_at - task.started_at) * 1000
                self._total_latency += latency
                self._stats["processed"] += 1
                self._stats["avg_latency_ms"] = (
                    self._total_latency / self._stats["processed"]
                )
                self._circuit_breakers.pop(task.name, None)

            except Exception as e:
                task.retries += 1
                if task.retries <= task.max_retries:
                    task.status = TaskStatus.RETRYING
                    self._stats["retries"] += 1
                    await asyncio.sleep(2 ** task.retries * 0.1)
                    await self._queue.put(
                        PrioritizedTask(
                            task.priority.value, time.time(), task.id, task
                        )
                    )
                else:
                    task.status = TaskStatus.FAILED
                    task.error = f"{type(e).__name__}: {str(e)}"
                    task.completed_at = time.time()
                    self._stats["failed"] += 1
                    logger.error(f"Pipeline task failed [{task.name}]: {e}")

                    if self._is_circuit_breaker_error(e):
                        self._circuit_breakers[task.name] = CircuitBreakerState.OPEN
                        asyncio.create_task(
                            self._reset_circuit_breaker(task.name)
                        )

            finally:
                self._queue.task_done()

    def _is_circuit_breaker_error(self, error: Exception) -> bool:
        error_str = str(error).lower()
        return any(
            keyword in error_str
            for keyword in ["connection", "timeout", "unavailable", "refused"]
        )

    async def _reset_circuit_breaker(self, name: str, delay: float = 30.0):
        await asyncio.sleep(delay)
        self._circuit_breakers[name] = CircuitBreakerState.HALF_OPEN
        await asyncio.sleep(5.0)
        self._circuit_breakers.pop(name, None)

    async def get_task(self, task_id: str) -> Optional[PipelineTask]:
        return self._tasks.get(task_id)

    async def cancel_task(self, task_id: str):
        task = self._tasks.get(task_id)
        if task and task.status in (TaskStatus.PENDING, TaskStatus.RETRYING):
            task.status = TaskStatus.CANCELLED

    async def wait_for_task(self, task_id: str,
                             timeout: Optional[float] = None) -> Optional[PipelineTask]:
        start = time.time()
        while True:
            task = self._tasks.get(task_id)
            if task and task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED):
                return task
            if timeout and (time.time() - start) > timeout:
                return None
            await asyncio.sleep(0.01)

    async def get_status(self, task_id: str) -> Optional[TaskStatus]:
        task = self._tasks.get(task_id)
        return task.status if task else None

    async def get_queue_size(self) -> int:
        return self._queue.qsize()

    async def get_stats(self) -> Dict:
        return {
            **self._stats,
            "queue_size": self._queue.qsize(),
            "pending_tasks": sum(
                1 for t in self._tasks.values()
                if t.status == TaskStatus.PENDING
            ),
            "active_workers": len(self._workers),
            "circuit_breakers_open": len([
                k for k, v in self._circuit_breakers.items()
                if v == CircuitBreakerState.OPEN
            ]),
        }

    async def cleanup_expired(self, max_age: float = 3600):
        now = time.time()
        expired = [
            tid for tid, task in self._tasks.items()
            if task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED)
            and (now - task.completed_at) > max_age
        ]
        for tid in expired:
            del self._tasks[tid]


class BatchProcessor:
    def __init__(self, pipeline: AsyncPipeline, batch_size: int = 100,
                 flush_interval: float = 1.0):
        self.pipeline = pipeline
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self._buffers: Dict[str, deque] = {}
        self._tasks: Dict[str, asyncio.Task] = {}
        self._locks: Dict[str, asyncio.Lock] = {}

    async def add_to_batch(self, batch_name: str, item: Any):
        if batch_name not in self._buffers:
            self._buffers[batch_name] = deque()
            self._locks[batch_name] = asyncio.Lock()
            self._tasks[batch_name] = asyncio.create_task(
                self._flush_loop(batch_name)
            )

        async with self._locks[batch_name]:
            self._buffers[batch_name].append(item)
            if len(self._buffers[batch_name]) >= self.batch_size:
                await self._flush(batch_name)

    async def _flush_loop(self, batch_name: str):
        while True:
            await asyncio.sleep(self.flush_interval)
            async with self._locks.get(batch_name, asyncio.Lock()):
                if self._buffers.get(batch_name):
                    await self._flush(batch_name)

    async def _flush(self, batch_name: str):
        buffer = self._buffers.get(batch_name)
        if not buffer or len(buffer) == 0:
            return
        items = list(buffer)
        buffer.clear()
        await self.pipeline.enqueue(
            f"batch:{batch_name}",
            items,
            priority=Priority.BACKGROUND
        )

    async def shutdown(self):
        for task in self._tasks.values():
            task.cancel()
        await asyncio.gather(*self._tasks.values(), return_exceptions=True)


class BulkProcessor:
    def __init__(self, process_func: Callable[[List[Any]], Awaitable[int]],
                 batch_size: int = settings.pipeline_batch_size,
                 flush_interval: float = settings.pipeline_flush_interval,
                 max_queue_size: int = 50000):
        self.process_func = process_func
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self._queue: asyncio.Queue = asyncio.Queue(maxsize=max_queue_size)
        self._worker_task: Optional[asyncio.Task] = None
        self._running = False
        self._stats = {"batches_processed": 0, "items_processed": 0, "errors": 0}

    async def start(self):
        self._running = True
        self._worker_task = asyncio.create_task(self._worker())

    async def stop(self):
        self._running = False
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass
        remaining = self._queue.qsize()
        if remaining > 0:
            await self._flush_now()

    async def add(self, item: Any):
        await self._queue.put(item)

    async def _worker(self):
        buffer: List[Any] = []
        last_flush = time.time()

        while self._running:
            try:
                item = await asyncio.wait_for(
                    self._queue.get(), timeout=self.flush_interval
                )
                buffer.append(item)
            except asyncio.TimeoutError:
                pass

            should_flush = (
                len(buffer) >= self.batch_size
                or (buffer and time.time() - last_flush >= self.flush_interval)
            )

            if should_flush and buffer:
                await self._flush_buffer(buffer)
                buffer = []
                last_flush = time.time()

        if buffer:
            await self._flush_buffer(buffer)

    async def _flush_buffer(self, buffer: List[Any]):
        try:
            count = await self.process_func(buffer)
            self._stats["batches_processed"] += 1
            self._stats["items_processed"] += count
        except Exception as e:
            self._stats["errors"] += 1
            logger.error(f"Bulk process error: {e}")

    async def _flush_now(self):
        buffer = []
        while not self._queue.empty():
            try:
                buffer.append(self._queue.get_nowait())
            except asyncio.QueueEmpty:
                break
        if buffer:
            await self._flush_buffer(buffer)

    async def get_stats(self) -> Dict:
        return {**self._stats, "queue_size": self._queue.qsize()}


class RetryHandler:
    def __init__(self, max_retries: int = 3,
                 base_delay: float = 1.0,
                 max_delay: float = 60.0,
                 exponential_base: float = 2.0,
                 jitter: bool = True):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter

    async def execute(self, func: Callable[[], Awaitable[T]],
                       context: Optional[str] = None) -> T:
        import random
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                return await func()
            except Exception as e:
                last_exception = e
                if attempt < self.max_retries:
                    delay = min(
                        self.base_delay * (self.exponential_base ** attempt),
                        self.max_delay
                    )
                    if self.jitter:
                        delay *= random.uniform(0.5, 1.5)
                    logger.warning(
                        f"Retry {attempt + 1}/{self.max_retries} "
                        f"{'[' + context + '] ' if context else ''}"
                        f"in {delay:.1f}s: {e}"
                    )
                    await asyncio.sleep(delay)

        raise last_exception


pipeline = AsyncPipeline()
batch_processor = BatchProcessor(pipeline)
retry_handler = RetryHandler()
