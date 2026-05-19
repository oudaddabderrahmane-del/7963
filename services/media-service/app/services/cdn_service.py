import hashlib
import time
from typing import Literal

from app.config import settings


class CDNService:
    def __init__(self):
        self.cdn_url = settings.CDN_URL.rstrip("/")
        self.regions = {
            "us-east": "cdn-us.7963.com",
            "us-west": "cdn-us-west.7963.com",
            "eu-west": "cdn-eu.7963.com",
            "eu-central": "cdn-eu-central.7963.com",
            "asia-east": "cdn-asia.7963.com",
            "asia-south": "cdn-asia-south.7963.com",
        }

    def get_url(self, key: str, region: str | None = None) -> str:
        domain = self.regions.get(region, self.cdn_url) if region else self.cdn_url
        return f"{domain}/{key}"

    def get_hls_url(self, media_id: str, variant: str = "720p") -> str:
        return f"{self.cdn_url}/hls/{media_id}/{variant}/index.m3u8"

    def get_master_playlist_url(self, media_id: str) -> str:
        return f"{self.cdn_url}/hls/{media_id}/master.m3u8"

    def get_thumbnail_url(self, media_id: str, size: Literal["small", "medium", "large"] = "medium") -> str:
        return f"{self.cdn_url}/thumbnails/{media_id}/{size}.jpg"

    def get_live_hls_url(self, stream_key: str) -> str:
        return f"{self.cdn_url}/live/{stream_key}/index.m3u8"

    def get_live_playback_url(self, stream_key: str) -> str:
        return f"{self.cdn_url}/live/{stream_key}/index.m3u8"

    def get_best_region(self, user_lat: float | None = None, user_lon: float | None = None) -> str:
        return "us-east"

    def sign_url(self, url: str, expires_in: int = 3600) -> str:
        expiry = int(time.time()) + expires_in
        key = hashlib.md5(f"{url}{expiry}{settings.SECRET_KEY}".encode()).hexdigest()
        return f"{url}?expires={expiry}&sig={key[:16]}"


cdn_service = CDNService()
