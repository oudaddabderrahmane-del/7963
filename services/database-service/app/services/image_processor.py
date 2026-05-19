import io
import os
import hashlib
import logging
from pathlib import Path
from typing import BinaryIO
from PIL import Image

from app.config import settings

logger = logging.getLogger("image_processor")

SIZES = {
    "original": (None, None),
    "large": (1920, 1080),
    "medium": (800, 600),
    "small": (400, 300),
    "thumbnail": (200, 150),
    "avatar": (120, 120),
}

FOLDERS = {
    "logo": "logos",
    "car": "cars",
    "motorcycle": "bikes",
    "track": "tracks",
    "thumbnail": "thumbnails",
}


class ImageProcessor:
    def __init__(self):
        self._s3 = None
        self._bucket = settings.R2_BUCKET
        self._public_url = settings.R2_PUBLIC_URL.rstrip("/")

    async def _get_s3(self):
        if self._s3 is None:
            import aioboto3
            session = aioboto3.Session()
            self._s3 = session.client(
                "s3",
                endpoint_url=f"https://{settings.R2_ACCOUNT_ID}.r2.cloudflarestorage.com",
                aws_access_key_id=settings.R2_ACCESS_KEY,
                aws_secret_access_key=settings.R2_SECRET_KEY,
                region_name="auto",
            )
        return self._s3

    def _content_type(self, fmt: str) -> str:
        return f"image/{'jpeg' if fmt == 'JPEG' else fmt.lower()}"

    def _hash_path(self, data: bytes, folder: str, ext: str = "webp") -> str:
        h = hashlib.sha256(data).hexdigest()[:16]
        return f"{folder}/{h[:2]}/{h[2:4]}/{h}.{ext}"

    async def download(self, url: str, timeout: int = 30) -> bytes | None:
        import httpx
        try:
            async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                return resp.content
        except Exception as e:
            logger.warning("Download failed %s: %s", url, e)
            return None

    async def process_and_upload(
        self,
        image_data: bytes,
        image_type: str = "car",
        filename: str | None = None,
    ) -> dict | None:
        try:
            img = Image.open(io.BytesIO(image_data))
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            folder = FOLDERS.get(image_type, "general")
            results = {}

            for size_name, (max_w, max_h) in SIZES.items():
                if size_name == "original":
                    processed = img.copy()
                else:
                    processed = img.copy()
                    processed.thumbnail((max_w or 4096, max_h or 4096), Image.LANCZOS)

                buf = io.BytesIO()
                processed.save(buf, format="WEBP", quality=85, optimize=True)
                buf.seek(0)
                data = buf.getvalue()

                subfolder = size_name if size_name != "original" else ""
                path_elements = [folder]
                if subfolder:
                    path_elements.append(subfolder)

                h = hashlib.sha256(data).hexdigest()[:16]
                object_key = f"{'/'.join(path_elements)}/{h[:2]}/{h[2:4]}/{h}.webp"

                await self._upload(object_key, data, "image/webp")
                url = f"{self._public_url}/{object_key}"
                results[size_name] = url

            logger.info("Uploaded %s images for %s", image_type, filename or "unknown")
            return results

        except Exception as e:
            logger.exception("Image processing failed: %s", e)
            return None

    async def _upload(self, key: str, data: bytes, content_type: str) -> bool:
        try:
            s3 = await self._get_s3()
            await s3.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
                CacheControl="public, max-age=31536000, immutable",
            )
            return True
        except Exception as e:
            logger.warning("S3 upload failed %s: %s", key, e)
            return False

    async def upload_logo(self, image_data: bytes, company_slug: str) -> str | None:
        folder = FOLDERS["logo"]
        h = hashlib.sha256(image_data).hexdigest()[:16]
        key = f"{folder}/{company_slug}/{h}.webp"
        success = await self._upload(key, image_data, "image/webp")
        if success:
            return f"{self._public_url}/{key}"
        return None

    async def process_model_image(self, image_data: bytes, model_id: str) -> dict | None:
        return await self.process_and_upload(image_data, "car", model_id)

    async def process_track_image(self, image_data: bytes, track_slug: str) -> dict | None:
        return await self.process_and_upload(image_data, "track", track_slug)


image_processor = ImageProcessor()
