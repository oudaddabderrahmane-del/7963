import logging
import os
import time
from typing import Any, Optional
from uuid import UUID

from app.config import settings
from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.media import MediaFile, MediaVariant
from sqlalchemy import select

logger = logging.getLogger("7963.cdn_engine")


class CDNEngine:
    STREAMING_LEVELS = {
        "1080p": {"width": 1920, "height": 1080, "bitrate": 5000000},
        "720p": {"width": 1280, "height": 720, "bitrate": 2800000},
        "480p": {"width": 854, "height": 480, "bitrate": 1400000},
        "mobile": {"width": 480, "height": 270, "bitrate": 600000},
    }

    async def get_streaming_url(self, media_id: str, preferred_resolution: str = "720p") -> dict:
        media = await db.fetch_one(select(MediaFile).where(MediaFile.id == media_id))
        if not media:
            return {"error": "Media not found"}

        if media.file_type != "video":
            return {"url": self._get_local_url(media.storage_path), "type": "direct"}

        target = self.STREAMING_LEVELS.get(preferred_resolution, self.STREAMING_LEVELS["720p"])
        best_variant = None

        if media.variants:
            for v in media.variants:
                variant_name = v.variant_type
                if variant_name == preferred_resolution:
                    best_variant = v
                    break
            if not best_variant:
                sorted_variants = sorted(
                    media.variants, key=lambda x: abs(
                        (x.height or 0) - target["height"]
                    )
                )
                best_variant = sorted_variants[0] if sorted_variants else None

        variants = []
        if media.variants:
            for v in media.variants:
                variants.append({
                    "type": v.variant_type,
                    "url": self._get_local_url(v.storage_path),
                    "width": v.width, "height": v.height,
                    "bitrate": v.bitrate,
                })

        primary_url = self._get_local_url(best_variant.storage_path) if best_variant else (
            self._get_local_url(media.storage_path)
        )

        return {
            "url": primary_url,
            "type": "adaptive" if len(variants) > 1 else "direct",
            "preferred_resolution": preferred_resolution,
            "variants": variants,
            "original": self._get_local_url(media.storage_path),
            "thumbnail": self._get_local_url(media.thumbnail_path) if media.thumbnail_path else None,
        }

    async def get_thumbnail_url(self, media_id: str, size: str = "medium") -> Optional[str]:
        media = await db.fetch_one(select(MediaFile).where(MediaFile.id == media_id))
        if not media:
            return None
        if size == "small":
            return self._get_local_url(media.thumbnail_small_path) if media.thumbnail_small_path else (
                self._get_local_url(media.thumbnail_path)
            )
        return self._get_local_url(media.thumbnail_path) if media.thumbnail_path else None

    async def prewarm_cache(self, media_id: str):
        media = await db.fetch_one(select(MediaFile).where(MediaFile.id == media_id))
        if not media:
            return

        urls = [self._get_local_url(media.storage_path)]
        if media.thumbnail_path:
            urls.append(self._get_local_url(media.thumbnail_path))

        import httpx
        async with httpx.AsyncClient() as client:
            for url in urls:
                try:
                    await client.head(url, timeout=5)
                except Exception:
                    pass

        logger.info(f"Cache prewarmed for media {media_id}")

    def _get_local_url(self, path: Optional[str]) -> Optional[str]:
        if not path:
            return None
        if path.startswith(("http://", "https://")):
            return path
        filename = os.path.basename(path)
        return f"/media/{filename}"

    async def get_optimal_resolution(self, user_bandwidth_kbps: Optional[int] = None) -> str:
        if user_bandwidth_kbps is None:
            return "720p"
        if user_bandwidth_kbps >= 10000:
            return "1080p"
        if user_bandwidth_kbps >= 5000:
            return "720p"
        if user_bandwidth_kbps >= 2000:
            return "480p"
        return "mobile"

    async def get_delivery_stats(self) -> dict:
        from app.models.media import MediaFile, MediaVariant
        from sqlalchemy import func as safunc

        total_media = await db.scalar(select(safunc.count(MediaFile.id))) or 0
        total_variants = await db.scalar(select(safunc.count(MediaVariant.id))) or 0
        processed = await db.scalar(
            select(safunc.count(MediaFile.id)).where(MediaFile.is_processed == True)
        ) or 0
        total_size = await db.scalar(
            select(safunc.sum(MediaFile.file_size_bytes))
        ) or 0

        return {
            "total_media": total_media,
            "total_variants": total_variants,
            "processed": processed,
            "total_size_bytes": total_size,
            "total_size_gb": round(total_size / (1024**3), 2),
            "streaming_levels": list(self.STREAMING_LEVELS.keys()),
            "region": "local",
        }


cdn_engine = CDNEngine()
