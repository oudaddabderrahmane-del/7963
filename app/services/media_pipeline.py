import logging
import os
import uuid
from pathlib import Path
from typing import Any, Optional, BinaryIO
from uuid import UUID

from app.config import settings
from app.core.database import db
from app.models.media import MediaFile, MediaVariant
from sqlalchemy import select, desc

logger = logging.getLogger("7963.media_pipeline")


class MediaPipelineService:
    STORAGE_BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "media")
    ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    ALLOWED_VIDEO_TYPES = {"video/mp4", "video/webm", "video/quicktime"}
    ALLOWED_TYPES = ALLOWED_IMAGE_TYPES | ALLOWED_VIDEO_TYPES

    def __init__(self):
        os.makedirs(self.STORAGE_BASE, exist_ok=True)
        os.makedirs(os.path.join(self.STORAGE_BASE, "raw"), exist_ok=True)
        os.makedirs(os.path.join(self.STORAGE_BASE, "processed"), exist_ok=True)
        os.makedirs(os.path.join(self.STORAGE_BASE, "thumbnails"), exist_ok=True)

    def _get_file_extension(self, mime_type: str) -> str:
        mapping = {
            "image/jpeg": ".jpg", "image/png": ".png",
            "image/webp": ".webp", "image/gif": ".gif",
            "video/mp4": ".mp4", "video/webm": ".webm",
            "video/quicktime": ".mov",
        }
        return mapping.get(mime_type, ".bin")

    def _detect_file_type(self, mime_type: str) -> str:
        if mime_type.startswith("image/"):
            return "image"
        if mime_type.startswith("video/"):
            return "video"
        return "other"

    def validate_file(self, mime_type: str, file_size: int) -> tuple[bool, str]:
        if mime_type not in self.ALLOWED_TYPES:
            return False, f"Unsupported file type: {mime_type}"
        max_size = 500 * 1024 * 1024
        if file_size > max_size:
            return False, f"File too large: {file_size} bytes (max {max_size})"
        return True, "valid"

    async def store_raw_file(self, user_id: str, file_data: bytes,
                              original_filename: str, mime_type: str) -> MediaFile:
        ext = self._get_file_extension(mime_type)
        file_id = str(uuid.uuid4())
        storage_filename = f"{file_id}{ext}"
        storage_path = os.path.join(self.STORAGE_BASE, "raw", storage_filename)

        with open(storage_path, "wb") as f:
            f.write(file_data)

        file_type = self._detect_file_type(mime_type)
        file_size = len(file_data)

        media = MediaFile(
            user_id=user_id,
            original_filename=original_filename,
            storage_path=storage_path,
            file_type=file_type,
            mime_type=mime_type,
            file_size_bytes=file_size,
            checksum=str(hash(file_data)),
            processing_status="pending",
        )
        async with db.get_session() as session:
            session.add(media)
            await session.commit()
            await session.refresh(media)

        return media

    async def process_image(self, media_id: str) -> MediaFile:
        async with db.get_session() as session:
            media = await session.get(MediaFile, media_id)
            if not media:
                raise ValueError(f"Media {media_id} not found")

            try:
                from PIL import Image
                img = Image.open(media.storage_path)
                media.width, media.height = img.size
                media.processing_status = "completed"
                media.is_processed = True

                thumb_path = os.path.join(self.STORAGE_BASE, "thumbnails", f"{media_id}_thumb.jpg")
                img.thumbnail((800, 800), Image.LANCZOS)
                img.save(thumb_path, "JPEG", quality=85)
                media.thumbnail_path = thumb_path

                thumb_small_path = os.path.join(self.STORAGE_BASE, "thumbnails", f"{media_id}_thumb_small.jpg")
                img.thumbnail((200, 200), Image.LANCZOS)
                img.save(thumb_small_path, "JPEG", quality=70)
                media.thumbnail_small_path = thumb_small_path

                media.metadata_json = media.metadata_json or {}
                media.metadata_json.update({
                    "width": media.width,
                    "height": media.height,
                    "format": img.format,
                })
            except Exception as e:
                media.processing_status = "failed"
                media.processing_error = str(e)
                logger.error(f"Image processing failed {media_id}: {e}")

            await session.commit()
            await session.refresh(media)
            return media

    async def process_video(self, media_id: str) -> MediaFile:
        async with db.get_session() as session:
            media = await session.get(MediaFile, media_id)
            if not media:
                raise ValueError(f"Media {media_id} not found")

            try:
                import subprocess
                probe_cmd = [
                    "ffprobe", "-v", "quiet", "-print_format", "json",
                    "-show_format", "-show_streams", media.storage_path,
                ]
                probe_result = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=30)
                import json as stdjson
                probe_data = stdjson.loads(probe_result.stdout)

                video_stream = next((s for s in probe_data.get("streams", []) if s.get("codec_type") == "video"), None)
                if video_stream:
                    media.width = int(video_stream.get("width", 0))
                    media.height = int(video_stream.get("height", 0))
                    media.fps = float(video_stream.get("r_frame_rate", "0/1").split("/")[0]) / max(
                        float(video_stream.get("r_frame_rate", "0/1").split("/")[1] if "/" in video_stream.get("r_frame_rate", "0/1") else 1), 1
                    ) if "/" in video_stream.get("r_frame_rate", "0/1") else 0

                format_info = probe_data.get("format", {})
                duration_str = format_info.get("duration", "0")
                media.duration_seconds = float(duration_str)
                bitrate_str = format_info.get("bit_rate", "0")
                media.bitrate = int(bitrate_str)

                thumb_path = os.path.join(self.STORAGE_BASE, "thumbnails", f"{media_id}_thumb.jpg")
                thumb_cmd = [
                    "ffmpeg", "-i", media.storage_path,
                    "-ss", str(max(float(duration_str) * 0.25, 0)),
                    "-vframes", "1",
                    "-vf", "scale=800:-1",
                    thumb_path, "-y",
                ]
                subprocess.run(thumb_cmd, capture_output=True, timeout=60)
                media.thumbnail_path = thumb_path

                output_720p = os.path.join(self.STORAGE_BASE, "processed", f"{media_id}_720p.mp4")
                transcode_cmd = [
                    "ffmpeg", "-i", media.storage_path,
                    "-vf", "scale=-2:720",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                    "-c:a", "aac", "-b:a", "128k",
                    output_720p, "-y",
                ]
                subprocess.run(transcode_cmd, capture_output=True, timeout=300)

                variant = MediaVariant(
                    media_id=media.id,
                    variant_type="720p",
                    storage_path=output_720p,
                    width=media.width,
                    height=720,
                    codec="h264",
                )
                session.add(variant)

                output_mobile = os.path.join(self.STORAGE_BASE, "processed", f"{media_id}_mobile.mp4")
                mobile_cmd = [
                    "ffmpeg", "-i", media.storage_path,
                    "-vf", "scale=-2:480",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "28",
                    "-c:a", "aac", "-b:a", "96k",
                    output_mobile, "-y",
                ]
                subprocess.run(mobile_cmd, capture_output=True, timeout=300)

                mobile_variant = MediaVariant(
                    media_id=media.id,
                    variant_type="480p",
                    storage_path=output_mobile,
                    width=int(media.width * 480 / media.height) if media.height else 0,
                    height=480,
                    codec="h264",
                )
                session.add(mobile_variant)

                media.processing_status = "completed"
                media.is_processed = True
                media.metadata_json = media.metadata_json or {}
                media.metadata_json.update({
                    "width": media.width,
                    "height": media.height,
                    "fps": media.fps,
                    "duration": media.duration_seconds,
                    "bitrate": media.bitrate,
                })

            except FileNotFoundError:
                media.processing_status = "pending"
                media.processing_error = "ffmpeg/ffprobe not found"
                logger.warning(f"ffmpeg not found for video processing {media_id}")
            except Exception as e:
                media.processing_status = "failed"
                media.processing_error = str(e)
                logger.error(f"Video processing failed {media_id}: {e}")

            await session.commit()
            await session.refresh(media)
            return media

    async def get_media_url(self, media_id: str, variant: str = "original") -> Optional[str]:
        media = await db.fetch_one(select(MediaFile).where(MediaFile.id == media_id))
        if not media:
            return None
        if variant == "original":
            return media.storage_path
        if variant in ("720p", "480p"):
            variant_obj = await db.fetch_one(
                select(MediaVariant).where(
                    MediaVariant.media_id == media_id,
                    MediaVariant.variant_type == variant,
                )
            )
            if variant_obj:
                return variant_obj.storage_path
        return media.thumbnail_path if variant == "thumbnail" else media.storage_path


media_pipeline = MediaPipelineService()
