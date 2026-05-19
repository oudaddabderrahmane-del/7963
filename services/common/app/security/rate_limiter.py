import time
from collections import defaultdict
from fastapi import Request
from fastapi.responses import JSONResponse
from common_pkg.app.security.errors import RateLimitError

class RateLimiter:
    def __init__(self):
        self.requests: dict[str, list[float]] = defaultdict(list)

    async def check(self, key: str, max_requests: int = 60, window_seconds: int = 60):
        now = time.time()
        window_start = now - window_seconds
        self.requests[key] = [t for t in self.requests[key] if t > window_start]
        if len(self.requests[key]) >= max_requests:
            retry_after = int(self.requests[key][0] + window_seconds - now)
            raise RateLimitError(retry_after=retry_after)
        self.requests[key].append(now)

    async def check_request(self, request: Request, max_requests: int = 60, window_seconds: int = 60):
        key = request.client.host if request.client else "unknown"
        await self.check(key, max_requests, window_seconds)

limiter = RateLimiter()
