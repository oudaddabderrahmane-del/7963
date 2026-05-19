import logging
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from typing import List, Optional, Tuple
from urllib.parse import urlparse

import aiofiles
import requests
from PIL import Image

from app.config import settings

logger = logging.getLogger(__name__)


class ImagePipeline:
    def __init__(self) -> None:
        os.makedirs(settings.IMAGE_DIR, exist_ok=True)
        os.makedirs(settings.THUMBNAIL_DIR, exist_ok=True)

    def download_image(self, url: str, vehicle_id: str) -> Optional[str]:
        if not url:
            return None
        ext = self._get_extension(url)
        file_path = os.path.join(settings.IMAGE_DIR, f"{vehicle_id}{ext}")

        for attempt in range(settings.MAX_RETRIES):
            try:
                resp = requests.get(url, timeout=30, stream=True)
                resp.raise_for_status()
                with open(file_path, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=8192):
                        f.write(chunk)
                logger.info("Downloaded %s -> %s", url, file_path)
                return file_path
            except requests.RequestException as exc:
                logger.warning("Download attempt %d/%d failed for %s: %s",
                               attempt + 1, settings.MAX_RETRIES, url, exc)
                if attempt < settings.MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)
                else:
                    logger.error("Failed to download %s after %d attempts", url, settings.MAX_RETRIES)
                    return None
        return None

    def optimize_image(self, file_path: str) -> str:
        try:
            img = Image.open(file_path)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            max_dim = 1920
            if img.width > max_dim or img.height > max_dim:
                ratio = max_dim / max(img.width, img.height)
                new_size = (int(img.width * ratio), int(img.height * ratio))
                img = img.resize(new_size, Image.LANCZOS)

            tmp_path = file_path + ".opt.jpg"
            img.save(tmp_path, "JPEG", quality=85, optimize=True)
            os.replace(tmp_path, file_path)
            logger.info("Optimized %s", file_path)
            return file_path
        except Exception as exc:
            logger.exception("Failed to optimize %s: %s", file_path, exc)
            return file_path

    def convert_to_webp(self, file_path: str) -> str:
        try:
            img = Image.open(file_path)
            webp_path = os.path.splitext(file_path)[0] + ".webp"
            img.save(webp_path, "WEBP", quality=80)
            logger.info("Converted %s -> %s", file_path, webp_path)
            return webp_path
        except Exception as exc:
            logger.exception("Failed to convert %s to WebP: %s", file_path, exc)
            return file_path

    def generate_thumbnail(self, file_path: str, size: Tuple[int, int] = (320, 180)) -> Optional[str]:
        try:
            img = Image.open(file_path)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            img.thumbnail(size, Image.LANCZOS)
            base = os.path.splitext(os.path.basename(file_path))[0]
            thumb_path = os.path.join(settings.THUMBNAIL_DIR, f"{base}_thumb.jpg")
            img.save(thumb_path, "JPEG", quality=80, optimize=True)
            logger.info("Thumbnail generated: %s", thumb_path)
            return thumb_path
        except Exception as exc:
            logger.exception("Failed to generate thumbnail for %s: %s", file_path, exc)
            return None

    def get_image_url(self, vehicle_id: str) -> Optional[str]:
        for ext in (".jpg", ".jpeg", ".png", ".webp"):
            path = os.path.join(settings.IMAGE_DIR, f"{vehicle_id}{ext}")
            if os.path.exists(path):
                return f"/images/{vehicle_id}{ext}"
        return None

    def batch_download(self, items: List[dict]) -> int:
        downloaded = 0
        with ThreadPoolExecutor(max_workers=settings.IMPORTER_WORKERS) as executor:
            futures = {}
            for item in items:
                url = item.get("image_url")
                vid = str(item.get("id", ""))
                if url and vid:
                    futures[executor.submit(self.download_image, url, vid)] = vid

            for future in as_completed(futures):
                result = future.result()
                if result:
                    downloaded += 1

        logger.info("Batch download complete: %d/%d downloaded", downloaded, len(futures))
        return downloaded

    def _get_extension(self, url: str) -> str:
        path = urlparse(url).path
        ext = os.path.splitext(path)[1].lower()
        if ext in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"):
            return ext
        return ".jpg"
