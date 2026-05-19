import hashlib
import json
import os
import uuid
from datetime import datetime
from typing import BinaryIO

from fastapi import UploadFile, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.media import MediaFile, MediaStatus, MediaType
from app.models.upload import UploadSession, UploadChunk
from app.services.storage_service import storage_service


ALLOWED_MIME_TYPES = {
    "video/mp4": "video",
    "video/quicktime": "video",
    "video/x-matroska": "video",
    "video/webm": "video",
    "video/x-msvideo": "video",
    "image/jpeg": "image",
    "image/png": "image",
    "image/webp": "image",
    "image/gif": "image",
    "audio/mpeg": "audio",
    "audio/wav": "audio",
    "audio/flac": "audio",
    "audio/ogg": "audio",
}

MEDIA_TYPE_LIMITS = {
    "short": {"max_duration": 60, "max_size": 500 * 1024 * 1024},
    "video": {"max_duration": 36000, "max_size": 20 * 1024 * 1024 * 1024},
    "image": {"max_duration": 0, "max_size": 50 * 1024 * 1024},
    "audio": {"max_duration": 36000, "max_size": 500 * 1024 * 1024},
}


def validate_media_type(mime_type: str) -> str | None:
    return ALLOWED_MIME_TYPES.get(mime_type)


def validate_upload(file_name: str, file_size: int, mime_type: str, media_type: str) -> None:
    media_class = validate_media_type(mime_type)
    if not media_class:
        raise HTTPException(status_code=400, detail=f"Unsupported mime type: {mime_type}")

    limits = MEDIA_TYPE_LIMITS.get(media_type, MEDIA_TYPE_LIMITS["video"])
    if file_size > limits["max_size"]:
        max_gb = limits["max_size"] / (1024 * 1024 * 1024)
        raise HTTPException(status_code=400, detail=f"File exceeds maximum size of {max_gb:.0f}GB")

    ext = os.path.splitext(file_name)[1].lower()
    if not ext:
        raise HTTPException(status_code=400, detail="File must have an extension")


async def start_upload_session(
    db: AsyncSession,
    user_id: str,
    file_name: str,
    file_size: int,
    mime_type: str,
    media_type: str,
    total_chunks: int,
    metadata: dict | None = None,
) -> UploadSession:
    validate_upload(file_name, file_size, mime_type, media_type)

    session = UploadSession(
        user_id=user_id,
        file_name=file_name,
        file_size=file_size,
        mime_type=mime_type,
        media_type=media_type,
        total_chunks=total_chunks,
        received_chunks=0,
        received_bytes=0,
        status="active",
        metadata_json=metadata or {},
    )
    db.add(session)
    await db.flush()

    media = MediaFile(
        user_id=user_id,
        file_name=file_name,
        file_size=file_size,
        mime_type=mime_type,
        media_type=media_type,
        original_url="",
        storage_key=f"uploads/{user_id}/{session.id}/{file_name}",
        status=MediaStatus.UPLOADING.value,
        upload_session_id=str(session.id),
        metadata_json=metadata or {},
    )
    db.add(media)
    await db.flush()

    return session


async def process_upload_chunk(
    db: AsyncSession,
    session_id: str,
    chunk_index: int,
    chunk_data: bytes,
    checksum: str | None = None,
) -> dict:
    result = await db.execute(select(UploadSession).where(UploadSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Upload session not found")
    if session.status != "active":
        raise HTTPException(status_code=400, detail="Upload session is not active")
    if session.is_paused:
        raise HTTPException(status_code=400, detail="Upload is paused")

    actual_checksum = hashlib.sha256(chunk_data).hexdigest()
    if checksum and actual_checksum != checksum:
        raise HTTPException(status_code=400, detail="Checksum mismatch")

    chunk_key = f"chunks/{session_id}/{chunk_index:06d}"
    await storage_service.upload_bytes(chunk_data, chunk_key)

    chunk_record = UploadChunk(
        session_id=session_id,
        chunk_index=chunk_index,
        chunk_size=len(chunk_data),
        storage_key=chunk_key,
        checksum=actual_checksum,
    )
    db.add(chunk_record)

    session.received_chunks += 1
    session.received_bytes += len(chunk_data)

    progress = (session.received_chunks / session.total_chunks) * 100

    await db.execute(
        select(MediaFile).where(MediaFile.upload_session_id == session_id)
    )
    media_result = await db.execute(
        select(MediaFile).where(MediaFile.upload_session_id == str(session_id))
    )
    media = media_result.scalar_one_or_none()
    if media:
        media.processing_progress = progress

    await db.flush()

    return {
        "chunk_index": chunk_index,
        "received": session.received_chunks,
        "total": session.total_chunks,
        "progress": progress,
        "is_complete": session.received_chunks >= session.total_chunks,
    }


async def complete_upload(
    db: AsyncSession,
    session_id: str,
    title: str | None = None,
    description: str | None = None,
) -> MediaFile:
    result = await db.execute(select(UploadSession).where(UploadSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Upload session not found")

    if session.received_chunks < session.total_chunks:
        raise HTTPException(
            status_code=400,
            detail=f"Upload incomplete: {session.received_chunks}/{session.total_chunks} chunks received",
        )

    media_result = await db.execute(
        select(MediaFile).where(MediaFile.upload_session_id == str(session_id))
    )
    media = media_result.scalar_one_or_none()
    if not media:
        raise HTTPException(status_code=404, detail="Media record not found")

    chunk_result = await db.execute(
        select(UploadChunk)
        .where(UploadChunk.session_id == session_id)
        .order_by(UploadChunk.chunk_index)
    )
    chunks = chunk_result.scalars().all()

    merged_key = f"uploads/{session.user_id}/{session_id}/{session.file_name}"
    await storage_service.merge_chunks(
        [c.storage_key for c in chunks],
        merged_key,
    )

    session.status = "completed"
    for chunk in chunks:
        await storage_service.delete_file(chunk.storage_key)
        await db.delete(chunk)

    media.storage_key = merged_key
    media.original_url = storage_service.get_file_url(merged_key)
    media.status = MediaStatus.UPLOADED.value
    media.title = title or session.file_name
    media.description = description
    media.file_size = session.received_bytes

    await db.flush()

    return media


async def get_upload_status(db: AsyncSession, session_id: str) -> dict:
    result = await db.execute(select(UploadSession).where(UploadSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Upload session not found")

    return {
        "session_id": str(session.id),
        "file_name": session.file_name,
        "file_size": session.file_size,
        "received_bytes": session.received_bytes,
        "total_chunks": session.total_chunks,
        "received_chunks": session.received_chunks,
        "progress": (session.received_chunks / session.total_chunks * 100) if session.total_chunks > 0 else 0,
        "status": session.status,
        "is_paused": session.is_paused,
    }


async def cancel_upload(db: AsyncSession, session_id: str) -> None:
    result = await db.execute(select(UploadSession).where(UploadSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Upload session not found")

    chunk_result = await db.execute(
        select(UploadChunk).where(UploadChunk.session_id == session_id)
    )
    for chunk in chunk_result.scalars().all():
        await storage_service.delete_file(chunk.storage_key)
        await db.delete(chunk)

    session.status = "cancelled"

    media_result = await db.execute(
        select(MediaFile).where(MediaFile.upload_session_id == str(session_id))
    )
    media = media_result.scalar_one_or_none()
    if media:
        media.status = MediaStatus.FAILED.value

    await db.flush()


async def pause_upload(db: AsyncSession, session_id: str) -> None:
    result = await db.execute(select(UploadSession).where(UploadSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Upload session not found")
    session.is_paused = True
    await db.flush()


async def resume_upload(db: AsyncSession, session_id: str) -> None:
    result = await db.execute(select(UploadSession).where(UploadSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Upload session not found")
    session.is_paused = False
    await db.flush()
