import hashlib
import hmac
import json
import re
import time
from datetime import datetime, timedelta
from typing import Any

from app.config import settings

try:
    from redis.asyncio import Redis
    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    redis_client = None


class SecurityService:
    RATE_LIMIT_WINDOW = 60
    RATE_LIMIT_MAX = 30
    LOGIN_RATE_LIMIT_MAX = 5
    LOGIN_RATE_LIMIT_WINDOW = 300

    SUSPICIOUS_PATTERNS = [
        r"\b(bot|crawl|spider|scraper)\b",
        r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$",
        r"(?:<[^>]*>|javascript:|onerror=|onload=)",
        r"(\b)(union|select|insert|drop|delete|update)(\b)",
    ]

    def __init__(self):
        self.secret_key = settings.SECRET_KEY

    async def check_rate_limit(self, key: str, max_requests: int | None = None, window: int | None = None) -> dict:
        if not redis_client:
            return {"allowed": True, "remaining": 999}

        max_r = max_requests or self.RATE_LIMIT_MAX
        win = window or self.RATE_LIMIT_WINDOW
        redis_key = f"ratelimit:{key}"

        try:
            current = await redis_client.get(redis_key)
            if current is None:
                await redis_client.setex(redis_key, win, 1)
                return {"allowed": True, "remaining": max_r - 1, "reset_in": win}

            count = int(current)
            if count >= max_r:
                ttl = await redis_client.ttl(redis_key)
                return {"allowed": False, "remaining": 0, "reset_in": ttl}

            await redis_client.incr(redis_key)
            return {"allowed": True, "remaining": max_r - count - 1, "reset_in": await redis_client.ttl(redis_key)}
        except Exception:
            return {"allowed": True, "remaining": 999}

    async def check_login_rate_limit(self, identifier: str) -> dict:
        return await self.check_rate_limit(
            f"login:{identifier}",
            self.LOGIN_RATE_LIMIT_MAX,
            self.LOGIN_RATE_LIMIT_WINDOW,
        )

    async def record_login_attempt(self, identifier: str, success: bool) -> None:
        if not redis_client:
            return
        key = f"login_history:{identifier}"
        try:
            await redis_client.lpush(key, json.dumps({
                "success": success,
                "timestamp": datetime.utcnow().isoformat(),
            }))
            await redis_client.ltrim(key, 0, 49)
            await redis_client.expire(key, 86400 * 30)
        except Exception:
            pass

    async def get_login_history(self, identifier: str) -> list[dict]:
        if not redis_client:
            return []
        try:
            data = await redis_client.lrange(f"login_history:{identifier}", 0, 49)
            return [json.loads(d) for d in data]
        except Exception:
            return []

    def detect_suspicious_activity(self, request_data: dict) -> dict:
        reasons = []
        score = 0

        user_agent = request_data.get("user_agent", "").lower()
        ip = request_data.get("ip", "")
        path = request_data.get("path", "")
        body = json.dumps(request_data.get("body", {}))

        for pattern in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, user_agent, re.IGNORECASE):
                score += 30
                reasons.append(f"Suspicious user agent pattern: {pattern}")
                break

        if any(kw in path.lower() for kw in ["admin", "config", ".env", "wp-", "xmlrpc"]):
            score += 40
            reasons.append(f"Suspicious path: {path}")

        xss_patterns = [r"<script", r"onerror\s*=", r"onload\s*=", r"javascript:"]
        for pat in xss_patterns:
            if re.search(pat, body, re.IGNORECASE) or re.search(pat, path, re.IGNORECASE):
                score += 50
                reasons.append("XSS attempt detected")
                break

        sql_patterns = [r"'\s*OR\s*'", r"1\s*=\s*1", r"UNION\s+SELECT", r"DROP\s+TABLE"]
        for pat in sql_patterns:
            if re.search(pat, body, re.IGNORECASE):
                score += 50
                reasons.append("SQL injection attempt detected")
                break

        return {
            "is_suspicious": score >= 50,
            "score": score,
            "reasons": reasons,
        }

    def validate_file_upload(self, filename: str, content_type: str, size: int) -> dict:
        reasons = []
        valid = True

        dangerous_extensions = {".exe", ".bat", ".cmd", ".com", ".msi", ".scr", ".ps1", ".vbs", ".dll", ".sys", ".bin", ".sh", ".bash"}
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if f".{ext}" in dangerous_extensions:
            valid = False
            reasons.append(f"Dangerous file extension: .{ext}")

        if size > settings.MAX_FILE_SIZE:
            valid = False
            reasons.append(f"File exceeds maximum size of {settings.MAX_FILE_SIZE / (1024*1024*1024):.0f}GB")

        allowed_types = [
            "image/jpeg", "image/png", "image/webp", "image/gif",
            "video/mp4", "video/webm", "video/quicktime", "video/x-matroska",
            "audio/mpeg", "audio/wav", "audio/flac", "audio/ogg",
            "application/pdf", "text/plain", "text/csv",
        ]

        if content_type not in allowed_types:
            valid = False
            reasons.append(f"Content type not allowed: {content_type}")

        return {"valid": valid, "reasons": reasons}

    def sanitize_filename(self, filename: str) -> str:
        sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", filename)
        sanitized = re.sub(r"\.{2,}", ".", sanitized)
        return sanitized[:255]

    async def is_token_revoked(self, jti: str) -> bool:
        if not redis_client:
            return False
        try:
            return await redis_client.get(f"revoked:{jti}") is not None
        except Exception:
            return False

    async def revoke_token(self, jti: str, expires_in: int = 86400) -> None:
        if not redis_client:
            return
        try:
            await redis_client.setex(f"revoked:{jti}", expires_in, "1")
        except Exception:
            pass

    async def record_device_session(self, user_id: str, device_id: str, session_data: dict) -> None:
        if not redis_client:
            return
        key = f"sessions:{user_id}:{device_id}"
        try:
            await redis_client.setex(key, 86400 * 7, json.dumps(session_data))
        except Exception:
            pass

    async def get_device_sessions(self, user_id: str) -> list[dict]:
        if not redis_client:
            return []
        try:
            keys = await redis_client.keys(f"sessions:{user_id}:*")
            sessions = []
            for key in keys:
                data = await redis_client.get(key)
                if data:
                    sessions.append(json.loads(data))
            return sessions
        except Exception:
            return []

    async def revoke_all_sessions(self, user_id: str) -> int:
        if not redis_client:
            return 0
        try:
            keys = await redis_client.keys(f"sessions:{user_id}:*")
            if keys:
                await redis_client.delete(*keys)
            return len(keys)
        except Exception:
            return 0


security_service = SecurityService()
